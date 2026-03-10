from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd


def convert(domain_dir: str) -> None:
    base = Path(domain_dir)
    src = base / "metadata_tables.csv"
    if not src.exists():
        raise FileNotFoundError(f"Missing {src}")

    df = pd.read_csv(src)
    out = base / "metadata.xlsx"

    with pd.ExcelWriter(out, engine="openpyxl") as writer:
        df.to_excel(writer, sheet_name="columns", index=False)
        df[df["key_type"] == "PK"].to_excel(writer, sheet_name="pk", index=False)
        df[df["key_type"] == "FK"].to_excel(writer, sheet_name="fk", index=False)

    print(f"Generated {out}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--domain-dir", required=True)
    args = parser.parse_args()
    convert(args.domain_dir)
