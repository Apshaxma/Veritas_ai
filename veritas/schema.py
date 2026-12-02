from datetime import date
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, StringConstraints

Text = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=3, max_length=400)
]
ShortList = Annotated[list[Text], Field(min_length=1, max_length=4)]


class Schema(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Request(Schema):
    question: Text
    scope: Text = "Recorded catalog"
    investigation: Literal["factual", "comparison", "technical", "academic"] = "factual"
    search: Literal["recorded", "tavily"] = "recorded"
    model: Literal["offline", "gemini", "ollama"] = "offline"
    searches: int = Field(4, ge=1, le=8)
    sources: int = Field(8, ge=1, le=12)
    rounds: int = Field(0, ge=0, le=1)
    start_date: date | None = None


class Plan(Schema):
    objective: Text
    scope: Text
    subquestions: ShortList
    queries: ShortList
    requirements: Text = "Prefer original measurements with identifiable provenance."
    expected: Text = (
        "A relevant passage for each subquestion with qualifications intact."
    )
    constraints: Text = "Use captured public material and retain disagreements."
    budget: Request


def plan(r: Request) -> Plan:
    import re

    parts = re.split(r"\s+(?:and|versus|vs\.?)\s+", r.question, flags=re.IGNORECASE)
    questions = [r.question]
    if len(parts) == 2 and all(len(p.strip(" ?.")) >= 3 for p in parts):
        questions = [p.strip(" ?.") for p in parts]
    # Keep the measured attribute on both sides of "compare X for A and B".
    shared = re.fullmatch(r"compare (.+?) for (.+?)", questions[0], re.IGNORECASE)
    if len(questions) == 2 and shared:
        questions[1] = f"{shared[1]} for {questions[1]}"[:400]
    return Plan(
        objective=r.question,
        scope=r.scope,
        subquestions=questions,
        queries=list(dict.fromkeys([r.question, *questions]))[:4],
        requirements={
            "factual": "Find attributable primary observations and explicitly dated records.",
            "comparison": "Obtain comparable measures for each subject with units and conditions.",
            "technical": "Prefer specifications, maintained documentation and reproducible measurements.",
            "academic": "Seek original methods, sampling details, limitations and independent studies.",
        }[r.investigation],
        budget=r,
    )
