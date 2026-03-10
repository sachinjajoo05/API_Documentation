# Enterprise Ontology + Knowledge Graph Pipeline (LangGraph + Azure-hosted Claude)

This repository now provides a **modular, scalable, domain-agnostic ontology engineering solution** using Python + LangGraph.

## Supported Inputs
- CSV tables (raw business data)
- Multi-sheet Excel metadata (PK/FK, datatypes, definitions, rules)
- SOP docs (text documents)
- XML schemas / config files

## Agentic Architecture (one step = one agent)
1. **Ingestion Agent**
2. **Data Profiling Agent**
3. **Schema Understanding Agent**
4. **Document Semantics Agent**
5. **Semantic Extraction Agent**
6. **Canonicalization Agent** (critical for enterprise ontology normalization)
7. **Ontology Design Agent**
8. **Constraint Engineering Agent**
9. **Instance Mapping Agent**
10. **Ontology Validation Agent**
11. **Reasoning Agent**
12. **RDF/OWL Generation Agent**
13. **Knowledge Graph Builder Agent**
14. **Documentation Agent**

Validation can route back to canonicalization when human feedback is provided.

---

## Azure Model Configuration
The pipeline defaults to the user-requested model settings:

- `provider=anthropic_azure`
- `endpoint=https://ngs-rnd-oai-resource.services.ai.azure.com/anthropic`
- `model_name=claude-opus-4-6`

Set key via env:

```bash
AZURE_LLM_API_KEY="<your key>"
# or
ANTHROPIC_AZURE_API_KEY="<your key>"
```

Optional overrides:

```bash
AZURE_LLM_PROVIDER=anthropic_azure
AZURE_LLM_ENDPOINT=https://ngs-rnd-oai-resource.services.ai.azure.com/anthropic
AZURE_LLM_MODEL=claude-opus-4-6
AZURE_LLM_API_VERSION=2024-12-01-preview
AZURE_LLM_TEMPERATURE=0.1
AZURE_LLM_MAX_TOKENS=2000
```

---

## Run

```bash
python app.py \
  --csv-dir ./data/csv \
  --excel-metadata ./data/metadata.xlsx \
  --sop-docs ./data/sop_1.txt ./data/sop_2.txt \
  --xml-docs ./data/schema.xml \
  --output-dir ./output
```

Optional HITL loop:

```bash
python app.py ... --human-feedback "Normalize Party/Customer naming"
```

---

## Outputs
- `ontology.ttl`
- `ontology.rdf`
- `ontology.owl`
- `ontology_documentation.json`

---

## Notes
- The code is intentionally modular for enterprise extension (graph DB writers, SHACL validator, async workers, queue-based orchestration).
- RDF/OWL serializations are generated with `rdflib` to align with W3C semantic web standards.
