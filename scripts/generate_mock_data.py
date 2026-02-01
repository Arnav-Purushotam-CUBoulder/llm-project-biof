from __future__ import annotations

import csv
from pathlib import Path


def main() -> None:
    rows = [
        {
            "study_id": "BIOF-001",
            "disease": "glioblastoma",
            "pathway": "interferon",
            "drug": "temozolomide",
            "signal_score": "0.82",
        },
        {
            "study_id": "BIOF-002",
            "disease": "melanoma",
            "pathway": "jak-stat",
            "drug": "nivolumab",
            "signal_score": "0.74",
        },
        {
            "study_id": "BIOF-003",
            "disease": "breast cancer",
            "pathway": "pi3k",
            "drug": "alpelisib",
            "signal_score": "0.68",
        },
    ]

    output_dir = Path("data/mock")
    output_dir.mkdir(parents=True, exist_ok=True)
    out = output_dir / "biomedical_signals.csv"

    with out.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

    print(f"wrote {out}")


if __name__ == "__main__":
    main()
