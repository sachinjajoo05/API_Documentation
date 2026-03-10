# Enterprise Ontology + Knowledge Graph Pipeline (LangGraph + Azure Anthropic)

This is a modular Python solution for automated ontology generation and knowledge graph population from:
- CSV tables
- Excel metadata (PK/FK, data types, business definitions)
- SOP documents
- XML schema/config files

## Model Defaults (as requested)
- provider: `anthropic_azure`
- endpoint: `https://ngs-rnd-oai-resource.services.ai.azure.com/anthropic`
- model: `claude-opus-4-6`

Set API key:

```bash
export AZURE_LLM_API_KEY="<your-key>"
# or
export ANTHROPIC_AZURE_API_KEY="<your-key>"
```

---

## 9-Phase Ontology Lifecycle Coverage
The LangGraph pipeline implements your required lifecycle explicitly:

1. **Phase 1 - Specification** → `specification_agent`
2. **Phase 2 - Discovery (Ontology Reuse Analysis)** → `reuse_analysis_agent`
3. **Phase 3 - Extraction (Knowledge Acquisition)** → `ingestion_agent`, `data_profiling_agent`, `schema_understanding_agent`, `document_semantics_agent`, `semantic_extraction_agent`
4. **Phase 4 - Alignment (Canonicalization)** → `canonicalization_agent`
5. **Phase 5 - Design (Conceptual Modeling)** → `ontology_design_agent`
6. **Phase 6 - Logic (Axiomatization)** → `constraint_engineering_agent`
7. **Phase 7 - Quality (Evaluation & Validation)** → `ontology_validation_agent`, `reasoning_agent`
8. **Phase 8 - Deployment (Implementation & Population)** → `rdf_generation_agent`, `deployment_agent`, `kg_builder_agent`
9. **Phase 9 - Operation (Governance & Versioning)** → `governance_agent`, `documentation_agent`

Conditional loop for HITL: validation can route back to canonicalization when `--human-feedback` is provided.

---

## Project Structure

```text
ontology_pipeline/
  agents/nodes.py
  core/config.py
  core/graph.py
  core/llm.py
  core/ontology.py
  io/loaders.py
  models/state.py
  prompts/templates.py
samples/
  retail_order_to_cash/
  telecom_fraud_detection/
scripts/build_sample_metadata_excel.py
```

---

## Run

```bash
python app.py \
  --csv-dir ./samples/retail_order_to_cash/csv \
  --excel-metadata ./samples/retail_order_to_cash/metadata.xlsx \
  --sop-docs ./samples/retail_order_to_cash/docs/sop_order_to_cash.txt \
  --xml-docs ./samples/retail_order_to_cash/docs/order_schema.xml \
  --output-dir ./output/retail
```

```bash
python app.py \
  --csv-dir ./samples/telecom_fraud_detection/csv \
  --excel-metadata ./samples/telecom_fraud_detection/metadata.xlsx \
  --sop-docs ./samples/telecom_fraud_detection/docs/sop_fraud_ops.txt \
  --xml-docs ./samples/telecom_fraud_detection/docs/fraud_detection_schema.xml \
  --output-dir ./output/telecom
```

If you only have metadata CSV, convert to Excel first:

```bash
python scripts/build_sample_metadata_excel.py --domain-dir ./samples/retail_order_to_cash
python scripts/build_sample_metadata_excel.py --domain-dir ./samples/telecom_fraud_detection
```

---

## Output Artifacts
- `ontology.ttl`
- `ontology.rdf`
- `ontology.owl`
- `ontology_documentation.json`
- `deployment_report.json`
- `governance_report.json`

