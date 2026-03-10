from __future__ import annotations

from pathlib import Path
from typing import Dict, List
import json

import pandas as pd
from lxml import etree


def load_csv_folder(csv_dir: str) -> Dict[str, List[dict]]:
    result: Dict[str, List[dict]] = {}
    path = Path(csv_dir)
    if not path.exists():
        return result
    for csv_file in path.glob("*.csv"):
        df = pd.read_csv(csv_file)
        result[csv_file.stem] = df.to_dict(orient="records")
    return result


def load_excel_metadata(excel_path: str) -> Dict[str, List[dict]]:
    result: Dict[str, List[dict]] = {}
    path = Path(excel_path)
    if not path.exists():
        return result
    xls = pd.ExcelFile(path)
    for sheet in xls.sheet_names:
        result[sheet] = pd.read_excel(path, sheet_name=sheet).fillna("").to_dict(orient="records")
    return result


def load_sop_documents(doc_paths: List[str]) -> Dict[str, str]:
    docs: Dict[str, str] = {}
    for p in doc_paths:
        file_path = Path(p)
        if file_path.exists():
            docs[file_path.name] = file_path.read_text(encoding="utf-8", errors="ignore")
    return docs


def load_xml_documents(xml_paths: List[str]) -> Dict[str, dict]:
    docs: Dict[str, dict] = {}
    for p in xml_paths:
        file_path = Path(p)
        if not file_path.exists():
            continue
        root = etree.fromstring(file_path.read_bytes())
        docs[file_path.name] = _etree_to_dict(root)
    return docs


def _etree_to_dict(t):
    children = list(t)
    if not children:
        return {t.tag: t.text}
    return {t.tag: [{child.tag: _etree_to_dict(child)} for child in children]}


def dump_json(data: dict, output_path: str) -> None:
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
