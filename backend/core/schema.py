from pydantic import BaseModel, Field
from typing import List

# ==========================================
# 1 AGENT
# ==========================================

# ==========================================
# 1.1 ORCHESTRATOR AGENT
# ==========================================

class SubQuery(BaseModel):
    step_id: int
    query: str
    depends_on: List[int] = Field(default_factory=list)

class OrchestratorOutput(BaseModel):
    original_query: str
    improved_query: str
    requires_decomposition: bool
    execution_mode: str
    reasoning: str
    sub_queries: List[SubQuery]

# ==========================================
# 1.2 CORRECTION / ASSESSMENT AGENT
# ==========================================

class AssessmentOutput(BaseModel):
    status: str
    reasoning: str
    extracted_facts: List[str]
    missing_information: List[str]

