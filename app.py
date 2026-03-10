from __future__ import annotations

import argparse
import json

from ontology_pipeline.core.config import AzureLLMConfig
from ontology_pipeline.core.graph import build_pipeline_graph


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Enterprise Ontology Generation Pipeline")
    parser.add_argument("--csv-dir", required=True, help="Directory with CSV files")
    parser.add_argument("--excel-metadata", default="", help="Metadata Excel workbook (optional but recommended)")
    parser.add_argument("--sop-docs", nargs="*", default=[], help="SOP text files")
    parser.add_argument("--xml-docs", nargs="*", default=[], help="XML files")
    parser.add_argument("--output-dir", default="output", help="Output directory")
    parser.add_argument("--human-feedback", default="", help="Optional review feedback for iterative canonicalization")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    llm_cfg = AzureLLMConfig.from_env()

    graph = build_pipeline_graph()
    initial_state = {
        "config": {"llm": llm_cfg},
        "input_paths": {
            "csv_dir": args.csv_dir,
            "excel_metadata": args.excel_metadata,
            "sop_docs": args.sop_docs,
            "xml_docs": args.xml_docs,
            "output_dir": args.output_dir,
        },
        "human_feedback": args.human_feedback or None,
        "errors": [],
        "checkpoints": [],
    }

    result = graph.invoke(initial_state)
    print("=== KG Summary ===")
    print(json.dumps(result.get("kg_summary", {}), indent=2))
    print("=== Artifacts ===")
    print(json.dumps(result.get("rdf_outputs", {}), indent=2))


if __name__ == "__main__":
    main()
