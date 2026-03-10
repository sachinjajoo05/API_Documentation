SPECIFICATION_PROMPT = """
You are an ontology requirements engineer.
Given available enterprise inputs and optional competency questions, produce ontology requirements.
Input summary: {input_summary}
Return strict JSON:
{{
  "domain_scope": "",
  "competency_questions": [""],
  "must_have_classes": [""],
  "must_have_relations": [""],
  "non_functional_requirements": [""]
}}
"""

REUSE_ANALYSIS_PROMPT = """
You are an ontology reuse analyst.
Given requirements and discovered concepts, suggest candidate standards/ontologies to reuse.
Requirements: {requirements_json}
Return strict JSON:
{{
  "candidate_ontologies": [{{"name": "", "why": "", "import_strategy": ""}}],
  "reuse_decisions": [""],
  "new_concepts_needed": [""]
}}
"""

DATA_PROFILING_PROMPT = """
You are a data profiling expert.
Given tabular data sample:
{data_sample}
Return strict JSON:
{{
  "tables": [{{"name": "", "row_count_estimate": 0, "columns": [""], "candidate_keys": [""]}}],
  "quality_flags": [""],
  "notes": [""]
}}
"""

SCHEMA_UNDERSTANDING_PROMPT = """
You are a metadata engineer.
Metadata workbook sample:
{metadata_sample}
Return strict JSON:
{{
  "tables": [{{"name": "", "columns": [{{"name": "", "datatype": ""}}]}}],
  "pk": [{{"table": "", "column": ""}}],
  "fk": [{{"from_table": "", "from_column": "", "to_table": "", "to_column": ""}}],
  "rules": [""]
}}
"""

DOCUMENT_SEMANTICS_PROMPT = """
You are a business analyst.
SOP and XML semantic content:
{docs_sample}
Return strict JSON:
{{
  "business_terms": [{{"term": "", "definition": ""}}],
  "processes": [{{"name": "", "steps": [""]}}],
  "constraints": [""]
}}
"""

SEMANTIC_EXTRACTION_PROMPT = """
You are an ontology engineer.
Inputs:
- profiling: {profiling}
- schema: {schema}
- docs: {docs}
Return strict JSON:
{{
  "candidate_classes": [{{"name": "", "description": "", "parent": ""}}],
  "candidate_object_properties": [{{"name": "", "domain": "", "range": "", "justification": ""}}],
  "candidate_data_properties": [{{"name": "", "domain": "", "range": "string", "source_column": ""}}],
  "constraints": [""]
}}
"""

CANONICALIZATION_PROMPT = """
You are a canonical ontology modeling expert.
Normalize synonyms, naming conventions, and duplicate concepts.
Input semantics:
{semantics_json}
Return strict JSON:
{{
  "canonical_classes": [{{"name": "", "aliases": [""], "description": "", "parent": ""}}],
  "canonical_object_properties": [{{"name": "", "aliases": [""], "domain": "", "range": ""}}],
  "canonical_data_properties": [{{"name": "", "aliases": [""], "domain": "", "range": ""}}],
  "normalization_notes": [""]
}}
"""

ONTOLOGY_DESIGN_PROMPT = """
Build formal OWL ontology design from canonical model:
{canonical_json}
Return strict JSON:
{{
  "classes": [{{"name": "", "description": "", "parent": ""}}],
  "object_properties": [{{"name": "", "domain": "", "range": ""}}],
  "data_properties": [{{"name": "", "domain": "", "range": "string"}}],
  "constraints": [""]
}}
"""

CONSTRAINT_ENGINEERING_PROMPT = """
Generate ontology constraints (cardinality, domain/range restrictions, disjointness where suitable).
Input ontology draft:
{ontology_json}
Return strict JSON with keys:
- shacl_like_constraints: array
- owl_axioms: array
- notes: array
"""

INSTANCE_MAPPING_PROMPT = """
Map source rows to ontology instances and key identity strategy.
Ontology:
{ontology_json}
Data sample:
{data_sample}
Return strict JSON:
{{
  "identity_strategy": "",
  "instance_class_map": [{{"table": "", "class": ""}}],
  "relationship_mapping": [{{"fk": "", "property": ""}}]
}}
"""

VALIDATION_PROMPT = """
Validate ontology consistency using schema and constraints.
Ontology:
{ontology_json}
Schema:
{schema_json}
Constraints:
{constraints_json}
Return strict JSON:
{{"valid": true, "issues": [""], "fixes": [""]}}
"""

REASONING_PROMPT = """
Perform lightweight reasoning suggestions over ontology model.
Ontology:
{ontology_json}
Return strict JSON:
{{
  "inferred_relations": [""],
  "redundant_relations": [""],
  "class_hierarchy_observations": [""]
}}
"""
