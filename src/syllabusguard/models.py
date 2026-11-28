"""Bounded contracts shared by Python, HTTP and CLI."""

from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, model_validator

ShortText = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=200)]
Identifier = Annotated[str, StringConstraints(pattern=r"^[A-Za-z0-9_-]{1,64}$")]


class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Topic(StrictModel):
    id: Identifier
    title: ShortText
    aliases: list[ShortText] = Field(default_factory=list, max_length=20)
    weight: float = Field(default=1, gt=0, le=100, allow_inf_nan=False)
    prerequisites: list[Identifier] = Field(default_factory=list, max_length=30)


class Syllabus(StrictModel):
    title: ShortText = "My syllabus"
    topics: list[Topic] = Field(min_length=1, max_length=100)

    @model_validator(mode="after")
    def check_graph(self):
        mapping = {t.id: t for t in self.topics}
        if len(mapping) != len(self.topics):
            raise ValueError("Topic IDs must be unique")
        visited, active = set(), set()

        def visit(key):
            if key not in mapping:
                raise ValueError(f"Unknown prerequisite: {key}")
            if key in active:
                raise ValueError("Prerequisites must not contain cycles")
            if key in visited:
                return
            active.add(key)
            for parent in mapping[key].prerequisites:
                visit(parent)
            active.remove(key)
            visited.add(key)

        for key in mapping:
            visit(key)
        return self


class AnalysisRequest(StrictModel):
    syllabus: Syllabus
    material: str = Field(min_length=1, max_length=200_000)

    @model_validator(mode="after")
    def nonempty_material(self):
        if not self.material.strip():
            raise ValueError("Study material must not be blank")
        return self


class Reference(StrictModel):
    id: str
    title: str
    publisher: str
    url: str
    topics: list[str]


class Evidence(StrictModel):
    excerpt: str
    matched_alias: str | None = None
    token_overlap: float


class TopicResult(StrictModel):
    id: str
    title: str
    status: Literal["covered", "partial", "missing"]
    evidence: Evidence | None
    references: list[Reference]
    unmet_prerequisites: list[str]


class Report(StrictModel):
    version: str = "0.1.0"
    syllabus_title: str
    coverage_percent: float
    topics: list[TopicResult]
    missing_topics: list[str]
    knowledge_gaps: list[str]
    limitations: list[str]
