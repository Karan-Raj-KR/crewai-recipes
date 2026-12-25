# Contributing to crewai-recipes

Thank you for your interest in contributing! `crewai-recipes` grows through community recipes — your workflow automation idea could help thousands of developers.

Please take a few minutes to read this guide before opening a PR.

---

## Table of Contents

0. [First time contributing to open source? Start here](#first-time-contributing-to-open-source-start-here)
1. [Code of Conduct](#code-of-conduct)
2. [How to Add a New Recipe](#how-to-add-a-new-recipe)
   - [Quick Start: Use the Template](#quick-start-use-the-template)
3. [Recipe Structure](#recipe-structure)
4. [Coding Style](#coding-style)
5. [Running Recipes with Docker](#running-recipes-with-docker)
6. [Pull Request Process](#pull-request-process)
7. [Issue Labels](#issue-labels)
8. [Improving Existing Recipes](#improving-existing-recipes)

---

## First time contributing to open source? Start here

You don't need any prior open-source experience. If this is your first PR, follow these steps:

1. **Pick an unassigned [good first issue](https://github.com/Karan-Raj-KR/crewai-recipes/issues?q=is%3Aopen+is%3Aissue+label%3A%22good+first+issue%22+no%3Aassignee).** Read the whole issue. Each one lists the files to touch and a checklist that defines "done".
2. **Claim it** by commenting `/assign`. A bot assigns you within a minute. You can hold **2 open assignments** at a time, and `/unassign` releases one.
3. **Fork** the repo (the "Fork" button, top-right on GitHub) and clone *your fork*:
   ```bash
   git clone https://github.com/<your-username>/crewai-recipes.git
   cd crewai-recipes
   git checkout -b fix/issue-<number>
   ```
4. **Make the change**, then check it locally (see [Testing](#testing)). For docs-only changes, preview the Markdown on GitHub.
5. **Commit and push:**
   ```bash
   git add .
   git commit -m "docs: short summary of the change"
   git push -u origin fix/issue-<number>
   ```
6. **Open a pull request.** GitHub shows a "Compare & pull request" button after you push. Fill in the template and include `Closes #<number>`.
7. **Watch CI.** If a check goes red, click it to see why. Most first-time failures are formatting, and `ruff format <folder>` fixes them. If you can't tell what's wrong, ask in the PR.
8. **Respond to review.** If a maintainer asks for changes, push more commits to the same branch and the PR updates itself.

**Stuck?** Comment on the issue or PR. Questions are welcome; nobody expects you to know everything.
**Gone quiet?** If an assignment has no activity for 3 weeks, a bot checks in. If there's no reply a week later, the issue is freed for someone else. You can always claim it again.

### Zero-install path (Codespaces)

Prefer not to install anything locally? Open the repository and click **Code → Codespaces → Create codespace on main**. The dev container installs the development tools, playground dependencies, and the lead-qualification recipe dependencies. Ruff, pytest, and the playground are ready to use, and port 8000 is forwarded.

---

## Code of Conduct

This project follows the [Contributor Covenant](./CODE_OF_CONDUCT.md). By participating, you agree to uphold its standards. Please report unacceptable behavior to the maintainers.

---

## How to Add a New Recipe

### 1. Open an issue first (for new recipes)

Before building a brand-new recipe, [open a "Recipe Proposal" issue](https://github.com/Karan-Raj-KR/crewai-recipes/issues/new?template=recipe_proposal.yml) so maintainers can:

- Confirm the idea fits the project scope
- Prevent duplicate effort
- Help shape the agent/task design early

You can skip this step for **bug fixes**, **documentation improvements**, or **minor enhancements** to existing recipes.

### 2. Fork & branch

```bash
# Fork on GitHub, then:
git clone https://github.com/<your-username>/crewai-recipes.git
cd crewai-recipes
git checkout -b recipe/my-awesome-recipe
```

### 3. Start from the template (recommended)

Use the template recipe to avoid missing files and boilerplate errors:

```bash
cp -r recipes/_template recipes/my-awesome-recipe
cd recipes/my-awesome-recipe
```

The template includes:
- All required file structure (`agents.py`, `tasks.py`, `crew.py`, `llm.py`, `run.py`)
- `llm.py` **configured and ready to use** (do not edit)
- TODO comments marking exactly what to customize
- A sample README with all required sections
- Correct `build_crew()` signature shape with docstrings linking `inputs.json`

Then simply replace the TODO comments with your agent/task definitions.

See **[recipes/_template/README.md](./recipes/_template/README.md)** for the full template walkthrough.

### 4. Customize your recipe

Edit the files marked with `TODO` comments:
- `agents.py` — define your agent(s)
- `tasks.py` — define your task(s)
- `crew.py` — update parameter names to match `inputs.json` keys
- `run.py` — add CLI arguments matching your crew
- `inputs.json` — define playground input descriptors
- `README.md` — document your recipe

**⚠️ Important:** Do NOT edit `llm.py`. It must remain exactly as copied. It carries the `openai/` model prefix and `max_retries` wiring that CrewAI's provider routing depends on.

### 5. Write your recipe

Follow the [Recipe Structure](#recipe-structure) and [Coding Style](#coding-style) sections below. For a full step-by-step walkthrough (copying an existing recipe, wiring up `llm.py`, running from a fresh venv), see **[docs/writing-a-recipe.md](./docs/writing-a-recipe.md)**.

### 6. Test it end-to-end

Run your recipe from a **fresh virtual environment** to make sure the `requirements.txt` is complete:

```bash
python -m venv test_venv
source test_venv/bin/activate
pip install -r recipes/my-awesome-recipe/requirements.txt
cd recipes/my-awesome-recipe
python run.py
```

### 7. Open a Pull Request

Push your branch and open a PR against `main`. Fill in the PR template completely.

---

## Recipe Structure

Every recipe **must** include:

| File | Purpose |
|------|---------|
| `agents.py` | Define all `Agent` objects with `role`, `goal`, `backstory`, and `llm` |
| `tasks.py` | Define all `Task` objects with `description`, `expected_output`, and `agent` |
| `crew.py` | Assemble the `Crew` with agents, tasks, and `process` |
| `main.py` | CLI entry point — accepts inputs and calls `crew.kickoff()` |
| `requirements.txt` | All dependencies with pinned versions |
| `.env.example` | List of required environment variables (values must be placeholders) |
| `README.md` | What the recipe does, inputs/outputs, sample run, and architecture diagram (ASCII is fine) |

**LLM requirement:** The default `llm` in every recipe must use **NVIDIA NIM**. Default to `qwen/qwen4-35b-a3b` (fast and reliable on the free tier) and make the model overridable via the `LLM_MODEL` environment variable. Copy the `get_llm()` pattern from an existing recipe's `llm.py` unchanged — it keeps the `openai/` model prefix and `max_retries` wiring that CrewAI's provider routing depends on. Supporting other providers as optional extras is fine.

---

## Running Recipes with Docker

Prefer not to touch your system Python? Every recipe can be run inside a Docker container — no virtual environments needed.

**Recommended — start the web playground (all recipes in one UI):**

```bash
# 1. Set your API key
cp playground/.env.example playground/.env
# Edit playground/.env: LLM_API_KEY=nvapi-your-key-here

# 2. Build and run
docker compose up playground
# Open http://localhost:8000
```

**Alternative — run a single CLI recipe:**

```bash
# Build (MODE=recipe + RECIPE=<name>)
docker build \
    --build-arg MODE=recipe \
    --build-arg RECIPE=lead-qualification \
    -t crewai-lead .

# Run — pass your .env at runtime (secrets never enter the image)
docker run --rm \
    --env-file recipes/lead-qualification/.env \
    crewai-lead \
    --company "Acme Corp" --description "A 40-person B2B SaaS startup"
```

For the full guide — Docker Compose, switching recipes, CI/CD tips, and troubleshooting — see **[docs/docker.md](./docs/docker.md)**.

---

## Coding Style

### Python version

Require **Python 3.10+**. Use `python_requires = ">=3.10"` if you add a `pyproject.toml`.

### Type hints

All public functions and class methods **must** have type hints:

```python
def build_crew(lead_data: dict[str, str]) -> Crew:
    """Build and return the lead qualification crew."""
    ...
```

### Docstrings

Use Google-style docstrings for modules, classes, and functions:

```python
def score_lead(lead: dict[str, str]) -> float:
    """Score an inbound lead based on ICP fit.

    Args:
        lead: Dictionary containing lead attributes (name, company, role, etc.)

    Returns:
        A score between 0.0 and 1.0 where 1.0 is a perfect ICP match.

    Raises:
        ValueError: If required lead fields are missing.
    """
    ...
```

### General rules

- Use `f-strings` over `.format()` or `%` formatting.
- Prefer `pathlib.Path` over `os.path` for file operations.
- Load environment variables with `python-dotenv`; never hardcode API keys.
- Keep `main.py` thin — logic belongs in `agents.py`, `tasks.py`, or `crew.py`.
- Avoid global mutable state.
- Run `ruff check .` before opening a PR (install: `pip install ruff`).

### Linting / formatting

We use **[Ruff](https://github.com/astral-sh/ruff)** for linting and formatting:

```bash
pip install ruff
ruff check recipes/my-awesome-recipe/
ruff format recipes/my-awesome-recipe/
```

CI will block PRs that fail Ruff checks.

All dev tools (including the exact Ruff version CI uses) are also pinned in **[`requirements-dev.txt`](./requirements-dev.txt)**:

```bash
pip install -r requirements-dev.txt
```

### Pre-commit hooks (optional but recommended)

The [pre-commit configuration](./.pre-commit-config.yaml) runs Ruff, whitespace,
YAML, and large-file checks before each commit. Install it in your local checkout:

```bash
pip install pre-commit
pre-commit install
```

Run `pre-commit run --all-files` to check the entire repository before opening a PR.
The hooks are optional; the existing CI checks remain authoritative.

### Make shortcuts (optional)

If you have `make` (preinstalled on Linux and macOS), the top-level
[`Makefile`](./Makefile) wraps the commands above. Run `make` to list them:

```bash
make install-dev               # pinned dev tools from requirements-dev.txt
make lint                      # ruff check + format check, same as CI
make check                     # lint + recipe contract + llm.py sync check
make install-faq-bot           # one recipe's requirements
make test-recipe RECIPE=faq-bot
make playground                # http://127.0.0.1:8000
```

`make lint` and `make contract` run the same commands as
[`ci.yml`](./.github/workflows/ci.yml), so if they pass locally, those CI jobs
should pass too. There's deliberately no target that installs every recipe into
one environment (see "Per-recipe isolation" in [`docs/DECISIONS.md`](./docs/DECISIONS.md)).

On Windows, `make` isn't installed by default. Either install it
(for example `winget install ezwinports.make`) and run it from Git Bash, or
use the plain commands in this guide. The Makefile is only a shortcut.

### Testing

We use `pytest` for unit and integration tests. Run tests locally from within the recipe directory:

```bash
pip install pytest pytest-mock
cd recipes/my-awesome-recipe
pytest -v
```

CI will block PRs if any test fails.

Tip: `pip install -r requirements-dev.txt` (see **[`requirements-dev.txt`](./requirements-dev.txt)**) installs `pytest`, `pytest-mock`, `httpx`, and Ruff in one go, pinned to match CI.

### Running tests locally

**Run a single recipe's tests** (from within that recipe's directory, after
`pip install -r requirements.txt`):

```bash
LLM_API_KEY=nvapi-test pytest -v
```

**Run every recipe's test suite** (needs every recipe's `requirements.txt`
installed in your environment; `_template` is a scaffold with no tests, so it's skipped):

```bash
for r in recipes/*/; do
  [ "$r" = "recipes/_template/" ] && continue
  (cd "$r" && LLM_API_KEY=nvapi-test pytest -q) || break
done
```

**Run the playground tests** (these live separately, under `playground/`):

```bash
cd playground && LLM_API_KEY=test-key pytest -v
```

**Why `LLM_API_KEY=nvapi-test`?** Each recipe's `get_llm()` (in `llm.py`) reads
the key when it's called, which happens as soon as a test builds a crew. If the
variable is unset, it raises `EnvironmentError`. Building the LLM object makes no
network call, so any placeholder works. See the docstring in
[`recipes/lead-qualification/llm.py`](./recipes/lead-qualification/llm.py).

**CI parity:** CI ([`.github/workflows/ci.yml`](./.github/workflows/ci.yml)) runs
the same `pytest` command per recipe, each in a fresh environment with only that
recipe's requirements. A local pass is a strong (though not guaranteed) signal.

---

## Pull Request Process

1. **Target branch:** `main`
2. **PR title format:** `feat(recipe): add my-awesome-recipe` or `fix(lead-qualification): handle missing email field`
3. **Fill in the PR template** — incomplete PRs may be closed without review.
4. **One recipe per PR** — keeps reviews focused.
5. A maintainer will review within **7 days**. We may ask for changes; please respond within 14 days or the PR may be closed.
6. PRs are merged by a maintainer via **squash merge**.

---

## Issue Labels

| Label | Meaning |
|-------|---------|
| `bug` | Something in an existing recipe is broken |
| `enhancement` | Improvement to the project in general |
| `recipe: new` | Proposal for a brand-new recipe |
| `recipe: improvement` | Enhancement to an existing recipe |
| `documentation` | Documentation-only change |
| `docs` | Documentation improvements tied to a specific recipe or guide |
| `good first issue` | Great for first-time contributors |
| `help wanted` | Maintainers need community help |
| `question` | Further information is requested |
| `duplicate` | Already reported / being tracked elsewhere |
| `invalid` | This doesn't seem right |
| `wontfix` | Out of scope for this project |

---

## Improving Existing Recipes

- **Bug fixes** — open an issue, then PR. Link the issue in the PR.
- **Documentation** — PRs welcome without a prior issue.
- **Performance / prompt tuning** — include before/after sample outputs in the PR description so reviewers can evaluate the improvement.

---

Thank you for helping make `crewai-recipes` better! 🚀
