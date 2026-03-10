from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict

from langchain_core.messages import HumanMessage, SystemMessage

from ontology_pipeline.core.llm import get_chat_model
from ontology_pipeline.core.ontology import build_graph, serialize_graph
from ontology_pipeline.io.loaders import dump_json, load_csv_folder, load_excel_metadata, load_sop_documents, load_xml_documents
from ontology_pipeline.models.state import PipelineState
from ontology_pipeline.prompts.templates import (
    CANONICALIZATION_PROMPT,
    CONSTRAINT_ENGINEERING_PROMPT,
    DATA_PROFILING_PROMPT,
    DOCUMENT_SEMANTICS_PROMPT,
    INSTANCE_MAPPING_PROMPT,
    ONTOLOGY_DESIGN_PROMPT,
    REASONING_PROMPT,
    REUSE_ANALYSIS_PROMPT,
    SCHEMA_UNDERSTANDING_PROMPT,
    SEMANTIC_EXTRACTION_PROMPT,
    SPECIFICATION_PROMPT,
    VALIDATION_PROMPT,
)


def _safe_json(content: str, default: Dict[str, Any] | None = None) -> Dict[str, Any]:
    if default is None:
        default = {}
    try:
        return json.loads(content)
    except Exception:
        start = content.find("{")
        end = content.rfind("}")
        if start >= 0 and end > start:
            try:
                return json.loads(content[start : end + 1])
            except Exception:
                return default
        return default


def _invoke_structured(state: PipelineState, system_text: str, user_prompt: str, default: Dict[str, Any]) -> Dict[str, Any]:
    model = get_chat_model(state["config"]["llm"])
    response = model.invoke([SystemMessage(content=system_text), HumanMessage(content=user_prompt)])
    return _safe_json(response.content if hasattr(response, "content") else str(response), default)


def specification_agent(state: PipelineState) -> PipelineState:
    input_summary = {
        "csv_dir": state["input_paths"].get("csv_dir", ""),
        "excel_metadata": state["input_paths"].get("excel_metadata", ""),
        "sop_count": len(state["input_paths"].get("sop_docs", [])),
        "xml_count": len(state["input_paths"].get("xml_docs", [])),
    }
    prompt = SPECIFICATION_PROMPT.format(input_summary=json.dumps(input_summary, indent=2))
    state["specification"] = _invoke_structured(
        state,
        "Define ontology requirements and competency questions.",
        prompt,
        {"domain_scope": "", "competency_questions": []},
    )
    state.setdefault("checkpoints", []).append("specification_complete")
    return state


def reuse_analysis_agent(state: PipelineState) -> PipelineState:
    prompt = REUSE_ANALYSIS_PROMPT.format(requirements_json=json.dumps(state.get("specification", {}), indent=2))
    state["reuse_analysis"] = _invoke_structured(
        state,
        "Perform ontology reuse analysis; prefer standards before creating new concepts.",
        prompt,
        {"candidate_ontologies": [], "reuse_decisions": []},
    )
    state.setdefault("checkpoints", []).append("reuse_analysis_complete")
    return state


def ingestion_agent(state: PipelineState) -> PipelineState:
    paths = state["input_paths"]
    state["dataframes"] = load_csv_folder(paths.get("csv_dir", ""))
    state["metadata"] = load_excel_metadata(paths.get("excel_metadata", ""))
    xml_docs = load_xml_documents(paths.get("xml_docs", []))
    txt_docs = load_sop_documents(paths.get("sop_docs", []))
    state["docs"] = {**txt_docs, **{k: json.dumps(v) for k, v in xml_docs.items()}}
    state.setdefault("checkpoints", []).append("ingestion_complete")
    return state


def data_profiling_agent(state: PipelineState) -> PipelineState:
    prompt = DATA_PROFILING_PROMPT.format(data_sample=json.dumps(state.get("dataframes", {}), indent=2)[:12000])
    state["profiling_report"] = _invoke_structured(state, "Profile enterprise tables.", prompt, {"tables": []})
    state.setdefault("checkpoints", []).append("data_profiling_complete")
    return state


def schema_understanding_agent(state: PipelineState) -> PipelineState:
    prompt = SCHEMA_UNDERSTANDING_PROMPT.format(metadata_sample=json.dumps(state.get("metadata", {}), indent=2)[:12000])
    state["schema_model"] = _invoke_structured(state, "Understand metadata schema and PK/FK.", prompt, {"tables": [], "pk": [], "fk": []})
    state.setdefault("checkpoints", []).append("schema_understanding_complete")
    return state


def document_semantics_agent(state: PipelineState) -> PipelineState:
    prompt = DOCUMENT_SEMANTICS_PROMPT.format(docs_sample=json.dumps(state.get("docs", {}), indent=2)[:12000])
    state["document_semantics"] = _invoke_structured(state, "Extract business semantics from SOP and XML.", prompt, {"business_terms": []})
    state.setdefault("checkpoints", []).append("document_semantics_complete")
    return state


def semantic_extraction_agent(state: PipelineState) -> PipelineState:
    prompt = SEMANTIC_EXTRACTION_PROMPT.format(
        profiling=json.dumps(state.get("profiling_report", {}), indent=2),
        schema=json.dumps(state.get("schema_model", {}), indent=2),
        docs=json.dumps(state.get("document_semantics", {}), indent=2),
    )
    state["extracted_semantics"] = _invoke_structured(state, "Extract ontology candidates.", prompt, {"candidate_classes": []})
    state.setdefault("checkpoints", []).append("semantic_extraction_complete")
    return state


def canonicalization_agent(state: PipelineState) -> PipelineState:
    prompt = CANONICALIZATION_PROMPT.format(semantics_json=json.dumps(state.get("extracted_semantics", {}), indent=2))
    state["canonical_model"] = _invoke_structured(state, "Canonicalize ontology names and aliases.", prompt, {"canonical_classes": []})
    state.setdefault("checkpoints", []).append("canonicalization_complete")
    return state


def ontology_design_agent(state: PipelineState) -> PipelineState:
    prompt = ONTOLOGY_DESIGN_PROMPT.format(canonical_json=json.dumps(state.get("canonical_model", {}), indent=2))
    state["ontology_model"] = _invoke_structured(state, "Design formal ontology.", prompt, {"classes": [], "object_properties": [], "data_properties": []})
    state.setdefault("checkpoints", []).append("ontology_design_complete")
    return state


def constraint_engineering_agent(state: PipelineState) -> PipelineState:
    prompt = CONSTRAINT_ENGINEERING_PROMPT.format(ontology_json=json.dumps(state.get("ontology_model", {}), indent=2))
    state["ontology_constraints"] = _invoke_structured(state, "Generate ontology constraints and axioms.", prompt, {"shacl_like_constraints": [], "owl_axioms": []})
    state.setdefault("checkpoints", []).append("constraint_engineering_complete")
    return state


def instance_mapping_agent(state: PipelineState) -> PipelineState:
    prompt = INSTANCE_MAPPING_PROMPT.format(
        ontology_json=json.dumps(state.get("ontology_model", {}), indent=2),
        data_sample=json.dumps(state.get("dataframes", {}), indent=2)[:12000],
    )
    state["instance_mappings"] = _invoke_structured(state, "Map table rows to ontology instances.", prompt, {"instance_class_map": []})
    state.setdefault("checkpoints", []).append("instance_mapping_complete")
    return state


def ontology_validation_agent(state: PipelineState) -> PipelineState:
    prompt = VALIDATION_PROMPT.format(
        ontology_json=json.dumps(state.get("ontology_model", {}), indent=2),
        schema_json=json.dumps(state.get("schema_model", {}), indent=2),
        constraints_json=json.dumps(state.get("ontology_constraints", {}), indent=2),
    )
    state["validation_report"] = _invoke_structured(state, "Validate ontology consistency.", prompt, {"valid": True, "issues": [], "fixes": []})
    state.setdefault("checkpoints", []).append("ontology_validation_complete")
    return state


def reasoning_agent(state: PipelineState) -> PipelineState:
    prompt = REASONING_PROMPT.format(ontology_json=json.dumps(state.get("ontology_model", {}), indent=2))
    state["reasoner_report"] = _invoke_structured(state, "Suggest inferred relationships.", prompt, {"inferred_relations": []})
    state.setdefault("checkpoints", []).append("reasoning_complete")
    return state


def rdf_generation_agent(state: PipelineState) -> PipelineState:
    g = build_graph(state.get("ontology_model", {}), state.get("dataframes", {}))
    state["rdf_outputs"] = serialize_graph(g, state["input_paths"].get("output_dir", "output"))
    state.setdefault("checkpoints", []).append("rdf_generation_complete")
    return state


def deployment_agent(state: PipelineState) -> PipelineState:
    output_dir = Path(state["input_paths"].get("output_dir", "output"))
    ttl_path = state.get("rdf_outputs", {}).get("ttl", "")
    deployment = {
        "target_triplestore": "GraphDB/Jena/Fuseki/Blazegraph (configure connector)",
        "ready": bool(ttl_path),
        "load_command_example": f"curl -X POST http://localhost:7200/repositories/enterprise/statements --data-binary @{ttl_path} -H 'Content-Type:text/turtle'" if ttl_path else "",
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
    }
    state["deployment_report"] = deployment
    dump_json(deployment, str(output_dir / "deployment_report.json"))
    state.setdefault("checkpoints", []).append("deployment_complete")
    return state


def governance_agent(state: PipelineState) -> PipelineState:
    ontology_blob = json.dumps(state.get("ontology_model", {}), sort_keys=True).encode("utf-8")
    version_hash = hashlib.sha256(ontology_blob).hexdigest()[:16]
    gov = {
        "ontology_version": f"v-{version_hash}",
        "change_policy": [
            "Re-run validation and reasoning on each source schema change",
            "Approve canonical mapping changes via human review",
            "Persist versioned artifacts in registry/object storage",
        ],
        "next_review_cycle_days": 30,
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
    }
    state["governance_report"] = gov
    dump_json(gov, f"{state['input_paths'].get('output_dir', 'output')}/governance_report.json")
    state.setdefault("checkpoints", []).append("governance_complete")
    return state


def kg_builder_agent(state: PipelineState) -> PipelineState:
    summary = {
        "tables": len(state.get("dataframes", {})),
        "nodes": sum(len(v) for v in state.get("dataframes", {}).values()),
        "classes": len(state.get("ontology_model", {}).get("classes", [])),
        "object_properties": len(state.get("ontology_model", {}).get("object_properties", [])),
        "data_properties": len(state.get("ontology_model", {}).get("data_properties", [])),
        "artifacts": state.get("rdf_outputs", {}),
    }
    state["kg_summary"] = summary
    state.setdefault("checkpoints", []).append("kg_builder_complete")
    return state


def documentation_agent(state: PipelineState) -> PipelineState:
    doc = {
        "specification": state.get("specification", {}),
        "reuse_analysis": state.get("reuse_analysis", {}),
        "profile": state.get("profiling_report", {}),
        "schema": state.get("schema_model", {}),
        "document_semantics": state.get("document_semantics", {}),
        "canonical_model": state.get("canonical_model", {}),
        "ontology": state.get("ontology_model", {}),
        "constraints": state.get("ontology_constraints", {}),
        "validation": state.get("validation_report", {}),
        "reasoner": state.get("reasoner_report", {}),
        "deployment": state.get("deployment_report", {}),
        "governance": state.get("governance_report", {}),
        "kg_summary": state.get("kg_summary", {}),
    }
    state["ontology_documentation"] = doc
    dump_json(doc, f"{state['input_paths'].get('output_dir', 'output')}/ontology_documentation.json")
    state.setdefault("checkpoints", []).append("documentation_complete")
    return state


def validation_router(state: PipelineState) -> str:
    if state.get("validation_report", {}).get("valid", True):
        return "reasoning"
    if state.get("human_feedback"):
        return "canonicalization"
    return "reasoning"
