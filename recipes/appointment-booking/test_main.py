"""Smoke, structural, and calendar helper tests for appointment-booking."""

import os
import sys
from pathlib import Path
from unittest.mock import MagicMock, patch

if sys.platform.startswith("win"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except AttributeError:
        pass

os.environ.setdefault("LLM_API_KEY", "nvapi-test")
sys.path.insert(0, str(Path(__file__).parent))

import main as recipe_main  # noqa: E402
from agents import build_agents  # noqa: E402
from crew import build_crew  # noqa: E402
from crewai import Process  # noqa: E402
from tasks import SIMULATED_AVAILABLE_SLOTS, build_tasks  # noqa: E402

BOOKING = {
    "name": "Priya Sharma",
    "email": "priya.sharma@example.com",
    "meeting_type": "Product Demo",
    "preferred_times": "Any morning slot this week",
    "notes": "Evaluating for a 15-person team",
}


def test_main_runs() -> None:
    mock_output = MagicMock()
    mock_output.__str__ = lambda self: (
        "Subject: Confirmation: Product Demo with Priya Sharma\n\n"
        "Dear Priya,\n\nThank you for reaching out..."
    )
    with patch("crewai.Crew.kickoff", return_value=mock_output):
        recipe_main.main()


def test_crew_structure() -> None:
    crew = build_crew(**BOOKING)

    assert [agent.role for agent in crew.agents] == [
        "Appointment Intake Specialist",
        "Calendar & Availability Coordinator",
        "Booking Confirmation Specialist",
    ]
    assert crew.process == Process.sequential
    assert len(crew.tasks) == 3
    for agent in crew.agents:
        assert agent.allow_delegation is False


def test_task_context_chaining() -> None:
    crew = build_crew(**BOOKING)
    intake_task, availability_task, confirmation_task = crew.tasks

    assert availability_task.context is not None
    assert intake_task in availability_task.context
    assert confirmation_task.context is not None
    assert intake_task in confirmation_task.context
    assert availability_task in confirmation_task.context


def test_inputs_interpolated_into_tasks() -> None:
    crew = build_crew(**BOOKING)
    intake_task, availability_task, confirmation_task = crew.tasks

    for value in BOOKING.values():
        assert value in intake_task.description
    assert BOOKING["name"] in confirmation_task.description
    assert BOOKING["email"] in confirmation_task.description
    assert SIMULATED_AVAILABLE_SLOTS[0] in availability_task.description


def test_simulated_calendar_is_deterministic() -> None:
    first = build_tasks(*build_agents(), **BOOKING)
    second = build_tasks(*build_agents(), **BOOKING)

    assert first[1].description == second[1].description
    assert SIMULATED_AVAILABLE_SLOTS
    assert len(set(SIMULATED_AVAILABLE_SLOTS)) == len(SIMULATED_AVAILABLE_SLOTS)
    assert all("30 min" in slot for slot in SIMULATED_AVAILABLE_SLOTS)


def test_blank_notes_use_default_placeholder() -> None:
    inputs = {key: value for key, value in BOOKING.items() if key != "notes"}
    tasks = build_tasks(*build_agents(), notes="   ", **inputs)

    assert "Notes       : None" in tasks[0].description


if __name__ == "__main__":
    test_main_runs()
    print("✅ appointment-booking: main() smoke test passed")
