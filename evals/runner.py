"""CLI and programmatic benchmark runner for CrewAI recipes."""

from __future__ import annotations

import argparse
import json
import sys
import time
from contextlib import redirect_stdout
from pathlib import Path
from typing import Any

from evals.evaluators.base import BaseEvaluator, EvaluationResult
from evals.evaluators.keyword_eval import KeywordEvaluator
from evals.evaluators.rubric_eval import RubricEvaluator
from evals.evaluators.schema_eval import SchemaEvaluator
from evals.reporter import BenchmarkReporter, BenchmarkRunRecord

DATASETS_DIR = Path(__file__).resolve().parent / "datasets"
RECIPES_DIR = DATASETS_DIR.parents[1] / "recipes"


def get_default_evaluators(metric_filter: str | None = None) -> list[BaseEvaluator]:
    evaluators: dict[str, BaseEvaluator] = {
        "schema": SchemaEvaluator(),
        "keyword": KeywordEvaluator(),
        "rubric": RubricEvaluator(),
    }
    if metric_filter is None:
        return list(evaluators.values())
    try:
        return [evaluators[metric_filter]]
    except KeyError:
        raise ValueError(f"Unknown metric: {metric_filter}") from None


def run_live_recipe(recipe_name: str, inputs: dict[str, Any]) -> str:
    recipe_dir = (RECIPES_DIR / recipe_name).resolve()
    if recipe_name.startswith("_") or recipe_dir.parent != RECIPES_DIR.resolve():
        raise ValueError("Choose a recipe from the repository's recipes directory.")
    crew_file = recipe_dir / "crew.py"
    if not crew_file.is_file():
        raise ValueError(f"Unknown recipe: {recipe_name}")

    # Use the playground's loader so sibling modules such as agents and tasks
    # never come from the previously evaluated recipe.
    with redirect_stdout(sys.stderr):
        from playground.main import isolated_recipe_context

        with isolated_recipe_context(recipe_dir, recipe_name) as context:
            crew = context.load_crew(crew_file).build_crew(**inputs)
            crew.verbose = False
            result = crew.kickoff()
    structured = getattr(result, "pydantic", None)
    return structured.model_dump_json() if structured is not None else str(result)


def run_benchmark_case(
    case: dict[str, Any],
    recipe_name: str,
    evaluators: list[BaseEvaluator],
    live: bool = False,
) -> BenchmarkRunRecord:
    case_id = case.get("id", "anonymous-case")
    expected = case.get("expected", {})

    output = ""
    start_time = time.perf_counter()

    if live:
        try:
            output = run_live_recipe(recipe_name, case.get("inputs", {}))
        except Exception as exc:  # noqa: BLE001
            duration_ms = (time.perf_counter() - start_time) * 1000
            failed_res = EvaluationResult(
                metric_name="execution",
                passed=False,
                score=0.0,
                feedback=f"Execution failed ({type(exc).__name__}).",
            )
            return BenchmarkRunRecord(
                recipe_name=recipe_name,
                case_id=case_id,
                results=[failed_res],
                latency_ms=duration_ms,
                passed=False,
            )
    else:
        # Hermetic offline mode: evaluate against recorded reference sample output
        output = case.get("sample_output", "")

    duration_ms = (time.perf_counter() - start_time) * 1000

    results = []
    case_passed = True
    for ev in evaluators:
        res = ev.evaluate(output=output, expected=expected)
        results.append(res)
        if not res.passed:
            case_passed = False

    return BenchmarkRunRecord(
        recipe_name=recipe_name,
        case_id=case_id,
        results=results,
        latency_ms=duration_ms,
        passed=case_passed,
    )


def run_evaluations(
    recipe_name: str | None = None,
    dataset_path: Path | None = None,
    metric_filter: str | None = None,
    live: bool = False,
) -> BenchmarkReporter:
    reporter = BenchmarkReporter()
    evaluators = get_default_evaluators(metric_filter=metric_filter)

    dataset_files: list[Path] = []
    if dataset_path:
        dataset_files = [dataset_path]
    elif recipe_name and recipe_name != "all":
        available = {path.stem: path for path in DATASETS_DIR.glob("*.json")}
        if recipe_name not in available:
            raise ValueError(f"No dataset for recipe: {recipe_name}")
        dataset_files = [available[recipe_name]]
    else:
        dataset_files = sorted(DATASETS_DIR.glob("*.json"))
    if not dataset_files:
        raise ValueError("No evaluation datasets found.")

    for d_path in dataset_files:
        current_recipe = d_path.stem
        try:
            cases = json.loads(d_path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError) as exc:
            raise ValueError(
                f"Could not read evaluation dataset {d_path.name}."
            ) from exc
        if (
            not isinstance(cases, list)
            or not cases
            or any(not isinstance(case, dict) for case in cases)
        ):
            raise ValueError(
                f"Dataset {d_path.name} must contain a nonempty list of cases."
            )

        for case in cases:
            rec = run_benchmark_case(
                case=case,
                recipe_name=current_recipe,
                evaluators=evaluators,
                live=live,
            )
            reporter.add_record(rec)

    return reporter


def main() -> None:
    parser = argparse.ArgumentParser(
        description="CrewAI Recipes Evaluation & Benchmark Runner"
    )
    parser.add_argument(
        "--recipe", type=str, default="all", help="Recipe name to evaluate (or 'all')"
    )
    parser.add_argument(
        "--all",
        action="store_true",
        help="Evaluate all recipes with available datasets",
    )
    parser.add_argument(
        "--dataset",
        type=Path,
        default=None,
        help="Path to custom evaluation dataset JSON",
    )
    parser.add_argument(
        "--metric",
        type=str,
        default=None,
        choices=("schema", "keyword", "rubric"),
        help="Filter metric ('schema', 'keyword', 'rubric')",
    )
    parser.add_argument(
        "--live",
        action="store_true",
        help="Run live crew execution instead of offline evaluation",
    )
    parser.add_argument(
        "--format",
        choices=["markdown", "json", "summary"],
        default="markdown",
        help="Output format",
    )

    args = parser.parse_args()

    recipe = "all" if args.all else args.recipe
    try:
        reporter = run_evaluations(
            recipe_name=recipe,
            dataset_path=args.dataset,
            metric_filter=args.metric,
            live=args.live,
        )
    except ValueError as exc:
        parser.error(str(exc))

    if args.format == "json":
        print(reporter.to_json())
    else:
        print(reporter.to_markdown())

    stats = reporter.summary_stats()
    if stats["failed"] > 0:
        sys.exit(1)


if __name__ == "__main__":
    main()
