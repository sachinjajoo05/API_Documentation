from __future__ import annotations

from typing import Any, Dict, List, Optional, TypedDict


class PipelineState(TypedDict, total=False):
    config: Dict[str, Any]
    input_paths: Dict[str, Any]

    # phase artifacts
    specification: Dict[str, Any]
    reuse_analysis: Dict[str, Any]

    # parsed inputs
    dataframes: Dict[str, List[Dict[str, Any]]]
    metadata: Dict[str, Any]
    docs: Dict[str, str]

    # extraction/design artifacts
    profiling_report: Dict[str, Any]
    schema_model: Dict[str, Any]
    document_semantics: Dict[str, Any]
    extracted_semantics: Dict[str, Any]
    canonical_model: Dict[str, Any]
    ontology_model: Dict[str, Any]
    ontology_constraints: Dict[str, Any]
    instance_mappings: Dict[str, Any]
    validation_report: Dict[str, Any]
    reasoner_report: Dict[str, Any]

    # deploy/ops artifacts
    deployment_report: Dict[str, Any]
    governance_report: Dict[str, Any]

    # outputs
    rdf_outputs: Dict[str, str]
    kg_summary: Dict[str, Any]
    ontology_documentation: Dict[str, Any]

    # control
    checkpoints: List[str]
    errors: List[str]
    human_feedback: Optional[str]
