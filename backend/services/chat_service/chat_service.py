from __future__ import annotations

import asyncio

from agents.correction_agent import correctness_agent
from agents.final_generator_agent import final_generator_agent
from agents.orchestrator_agent import orchestrator_agent
from services.rag.retrieval_service import retrieval_tool


async def answer_user_query(
    user_query: str,
    collection_name: str = "RAG_Search",
) -> str:
    """
    Complete RAG pipeline:

    User Query
        ↓
    Orchestrator
        ↓
    Sub-Queries
        ↓
    Parallel Retrieval
        ↓
    Parallel Correctness Assessment
        ↓
    Final Synthesis
        ↓
    Final Answer
    """

    if not user_query or not user_query.strip():
        raise ValueError("user_query must not be empty")

    # ----------------------------------------------------------
    # 1. ORCHESTRATE
    # ----------------------------------------------------------

    orchestration = await orchestrator_agent(
        user_query=user_query,
    )

    sub_queries = orchestration.sub_queries

    if not sub_queries:
        raise RuntimeError(
            "Orchestrator returned no sub-queries."
        )

    # ----------------------------------------------------------
    # 2. RETRIEVE
    # ----------------------------------------------------------

    queries = [
        sub_query.query
        for sub_query in sub_queries
    ]

    retrieval_results = await retrieval_tool(
        queries=queries,
        collection_name=collection_name,
    )

    if len(retrieval_results) != len(sub_queries):
        raise RuntimeError(
            "Retrieval result count does not match sub-query count."
        )

    # ----------------------------------------------------------
    # 3. ASSESS
    # ----------------------------------------------------------

    assessment_tasks = [
        correctness_agent(
            user_query=sub_query.query,
            context=context,
        )
        for sub_query, context in zip(
            sub_queries,
            retrieval_results,
        )
    ]

    assessments = await asyncio.gather(
        *assessment_tasks
    )

    # ----------------------------------------------------------
    # 4. SYNTHESIZE
    # ----------------------------------------------------------

    final_answer = await final_generator_agent(
        query=user_query,
        assessments=list(assessments),
    )

    return final_answer