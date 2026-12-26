
from urllib import response

from typing import List

from pydantic import BaseModel, Field

from config import client, MODEL
from api_retry import retry_gemini_call


# Represents one research task
class ResearchTask(BaseModel):
    task_id: int = Field(description="Unique task number")

    title: str = Field(
        description="Short title of the research task"
    )

    description: str = Field(
        description="Detailed explanation of what to research"
    )

    expected_output: str = Field(
        description="Expected result of completing this task"
    )


# Represents the complete research plan
class ResearchPlan(BaseModel):
    research_objective: str

    research_summary: str

    tasks: List[ResearchTask]


def create_research_plan(objective: str) -> ResearchPlan:

    if not isinstance(objective, str):
        raise TypeError("Research objective must be a string.")

    objective = objective.strip()

    if len(objective) < 15:
        raise ValueError(
            "Research objective must contain at least 15 characters."
        )

    if len(objective) > 2000:
        raise ValueError(
            "Research objective is too long. Maximum 2000 characters."
        )

    response = retry_gemini_call(
        client.models.generate_content,
        model=MODEL,
        contents=(
            "You are an expert research planning assistant.\n\n"
            "Break the following research objective into "
            "5 to 8 logical, actionable research tasks.\n\n"
            f"Research objective: {objective}"
        ),
        config={
            "response_mime_type": "application/json",
            "response_schema": ResearchPlan,
        }
    )

    if not response.text:
        raise ValueError("Gemini returned an empty research plan.")

    return ResearchPlan.model_validate_json(response.text)
