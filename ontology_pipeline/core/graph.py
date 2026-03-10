from __future__ import annotations

from langgraph.graph import END, StateGraph

from ontology_pipeline.agents.nodes import (
    canonicalization_agent,
    constraint_engineering_agent,
    data_profiling_agent,
    deployment_agent,
    documentation_agent,
    document_semantics_agent,
    governance_agent,
    ingestion_agent,
    instance_mapping_agent,
    kg_builder_agent,
    ontology_design_agent,
    ontology_validation_agent,
    rdf_generation_agent,
    reasoning_agent,
    reuse_analysis_agent,
    schema_understanding_agent,
    semantic_extraction_agent,
    specification_agent,
    validation_router,
)
from ontology_pipeline.models.state import PipelineState


def build_pipeline_graph():
    workflow = StateGraph(PipelineState)

    workflow.add_node("specification", specification_agent)
    workflow.add_node("reuse_analysis", reuse_analysis_agent)
    workflow.add_node("ingestion", ingestion_agent)
    workflow.add_node("data_profiling", data_profiling_agent)
    workflow.add_node("schema_understanding", schema_understanding_agent)
    workflow.add_node("document_semantics", document_semantics_agent)
    workflow.add_node("semantic_extraction", semantic_extraction_agent)
    workflow.add_node("canonicalization", canonicalization_agent)
    workflow.add_node("ontology_design", ontology_design_agent)
    workflow.add_node("constraint_engineering", constraint_engineering_agent)
    workflow.add_node("instance_mapping", instance_mapping_agent)
    workflow.add_node("ontology_validation", ontology_validation_agent)
    workflow.add_node("reasoning", reasoning_agent)
    workflow.add_node("rdf_generation", rdf_generation_agent)
    workflow.add_node("deployment", deployment_agent)
    workflow.add_node("governance", governance_agent)
    workflow.add_node("kg_builder", kg_builder_agent)
    workflow.add_node("documentation", documentation_agent)

    workflow.set_entry_point("specification")
    workflow.add_edge("specification", "reuse_analysis")
    workflow.add_edge("reuse_analysis", "ingestion")
    workflow.add_edge("ingestion", "data_profiling")
    workflow.add_edge("data_profiling", "schema_understanding")
    workflow.add_edge("schema_understanding", "document_semantics")
    workflow.add_edge("document_semantics", "semantic_extraction")
    workflow.add_edge("semantic_extraction", "canonicalization")
    workflow.add_edge("canonicalization", "ontology_design")
    workflow.add_edge("ontology_design", "constraint_engineering")
    workflow.add_edge("constraint_engineering", "instance_mapping")
    workflow.add_edge("instance_mapping", "ontology_validation")

    workflow.add_conditional_edges(
        "ontology_validation",
        validation_router,
        {"reasoning": "reasoning", "canonicalization": "canonicalization"},
    )

    workflow.add_edge("reasoning", "rdf_generation")
    workflow.add_edge("rdf_generation", "deployment")
    workflow.add_edge("deployment", "governance")
    workflow.add_edge("governance", "kg_builder")
    workflow.add_edge("kg_builder", "documentation")
    workflow.add_edge("documentation", END)

    return workflow.compile()
