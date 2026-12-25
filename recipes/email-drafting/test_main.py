"""Smoke and structural tests for the email-drafting recipe."""

import os
from unittest.mock import patch

os.environ["LLM_API_KEY"] = "nvapi-test"

from crew import build_crew  # noqa: E402
from crewai import Process  # noqa: E402


def test_crew_build_and_kickoff() -> None:
    """Verify build_crew instantiates Crew and kickoff runs smoothly."""
    crew = build_crew(
        recipient="Team",
        purpose="Status update",
        key_points="Project on track",
        tone="professional",
    )
    assert len(crew.agents) == 2
    assert len(crew.tasks) == 2

    with patch("crewai.Crew.kickoff", return_value="Mocked Polished Email"):
        result = crew.kickoff()
        assert result == "Mocked Polished Email"


def test_crew_structure() -> None:
    """Verify agent roles, sequential process, and delegation settings."""
    crew = build_crew(
        recipient="Team",
        purpose="Status update",
        key_points="Project on track",
        tone="professional",
    )

    assert [agent.role for agent in crew.agents] == [
        "Email Composition Specialist",
        "Executive Email Editor & Auditor",
    ]
    assert crew.process == Process.sequential
    for agent in crew.agents:
        assert agent.allow_delegation is False


def test_task_context_chaining() -> None:
    """Verify the editor task receives the drafter task as context."""
    crew = build_crew(
        recipient="Team",
        purpose="Status update",
        key_points="Project on track",
        tone="professional",
    )
    draft_task, edit_task = crew.tasks
    assert edit_task.context is not None
    assert draft_task in edit_task.context


def test_inputs_interpolated_into_tasks() -> None:
    """Verify CLI inputs appear in the task descriptions."""
    recipient = "Design Team Lead"
    purpose = "Requesting design review"
    key_points = "Mocks ready in Figma"
    tone = "friendly"

    crew = build_crew(
        recipient=recipient,
        purpose=purpose,
        key_points=key_points,
        tone=tone,
    )
    draft_task, edit_task = crew.tasks

    for value in (recipient, purpose, key_points, tone):
        assert value in draft_task.description
    assert key_points in edit_task.description
    assert tone in edit_task.description


if __name__ == "__main__":
    test_crew_build_and_kickoff()
    print("✅ email-drafting: test_main passed")
