# from pydantic import BaseModel, Field
# from enum import Enum
# from typing import List

# # ==========================================
# # 1 AGENT
# # ==========================================

# # ==========================================
# # 1.1 ORCHESTRATOR AGENT
# # ==========================================

# class SubQuery(BaseModel):
#     step_id: int
#     query: str
#     depends_on: List[int] = Field(default_factory=list)

# class OrchestratorOutput(BaseModel):
#     original_query: str
#     improved_query: str
#     requires_decomposition: bool
#     execution_mode: str
#     reasoning: str
#     sub_queries: List[SubQuery]

# # ==========================================
# # 1.2 CORRECTION / ASSESSMENT AGENT
# # ==========================================

# class RelevanceStatus(str, Enum):
#     FULLY_RELEVANT = "FULLY_RELEVANT"
#     PARTIALLY_RELEVANT = "PARTIALLY_RELEVANT"
#     IRRELEVANT = "IRRELEVANT"


# class CorrectnessOutput(BaseModel):
#     status: RelevanceStatus
#     reasoning: str
#     extracted_facts: list[str] = Field(default_factory=list)
#     missing_information: list[str] = Field(default_factory=list)


# class AssessmentStatus(str, Enum):
#     FULLY_RELEVANT = "FULLY_RELEVANT"
#     PARTIALLY_RELEVANT = "PARTIALLY_RELEVANT"
#     IRRELEVANT = "IRRELEVANT"


# class AssessmentOutput(BaseModel):
#     status: AssessmentStatus
#     reasoning: str
#     extracted_facts: list[str] = Field(default_factory=list)
#     missing_information: list[str] = Field(default_factory=list)

from __future__ import annotations

from enum import Enum

from pydantic import BaseModel, Field


class ExecutionMode(str, Enum):
    PARALLEL = "PARALLEL"
    SEQUENTIAL = "SEQUENTIAL"
    NONE = "NONE"


class SubQuery(BaseModel):
    step_id: int
    query: str
    depends_on: list[int] = Field(default_factory=list)


class OrchestratorOutput(BaseModel):
    original_query: str
    improved_query: str
    requires_decomposition: bool
    execution_mode: ExecutionMode
    reasoning: str
    sub_queries: list[SubQuery] = Field(default_factory=list)


class AssessmentStatus(str, Enum):
    FULLY_RELEVANT = "FULLY_RELEVANT"
    PARTIALLY_RELEVANT = "PARTIALLY_RELEVANT"
    IRRELEVANT = "IRRELEVANT"


class AssessmentOutput(BaseModel):
    status: AssessmentStatus
    reasoning: str
    extracted_facts: list[str] = Field(default_factory=list)
    missing_information: list[str] = Field(default_factory=list)