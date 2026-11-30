#!/usr/bin/env python3
"""Audit GOLD-01 negated rows (C1, C2) for double or ungrammatical negation.

Writes research/paper/negation_audit.csv: every flagged fixture row and every
identity-control row derived from one. Uses text only (no model, no
predictions) and changes no label or fixture text.

Flagging rules:
  double_negation     a sentence whose subject is "No ..." or "Nothing ..."
                      also carries an inserted "shall not" / "may not"
  negated_without     the inserted "not" scopes over a "without" phrase
  malformed_fallback  "It is not the case that ..." was prefixed to text that
                      is not a complete sentence (read by hand, listed below)

Rows with two negatives in different clauses (e.g. "culpable homicide not
amounting to murder shall not be punished") are grammatical, so they are
printed as reviewed but not flagged.
"""
from __future__ import annotations

import csv
import importlib.util
import json
import re
from pathlib import Path

_PROTOTYPE_ROOT = Path(__file__).resolve().parent.parent
AUDIT_PATH = _PROTOTYPE_ROOT.parent / "paper" / "negation_audit.csv"
BENCHMARK_PATH = _PROTOTYPE_ROOT / "outputs" / "controlled_verifier_benchmark.jsonl"
FIELDS = ("row_id", "row_type", "benchmark_id", "condition", "evidence_key",
          "expected_label", "text", "reason")

DOUBLE_NEGATION = re.compile(r"^(?:No|Nothing)\b.*?\b(?:shall|may) not\b")
NEGATED_WITHOUT = re.compile(r"\b(?:shall|may) not\b[^,;.]*\bwithout\b")
NEGATIVE_WORD = re.compile(r"\b(?:no|not|nor|nothing|without)\b", re.IGNORECASE)

# The builder's sentential fallback fires four times. Section 149 IPC yields a
# complete sentence; these three do not.
MALFORMED_FALLBACK = {
    "Article 31 in Constitution of India":
        "source is an '[Omitted]' heading and editorial note, not a sentence",
    "Section 2 in The Industrial Disputes Act, 1947":
        "source is a description of a definitions section with no main verb",
    "Section 201 in The Indian Penal Code, 1860":
        "source is a 'whoever' clause with no main clause",
}


def _controls_module():
    spec = importlib.util.spec_from_file_location(
        "run_identity_controls", Path(__file__).with_name("run_identity_controls.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def flag_reasons(item: dict, bare_text: str) -> list[str]:
    reasons = []
    sentences = re.split(r"(?<=\.)\s+", bare_text)
    if any(DOUBLE_NEGATION.search(s) for s in sentences):
        reasons.append("double_negation: negative subject (No/Nothing) plus inserted 'not'")
    if any(NEGATED_WITHOUT.search(s) for s in sentences):
        reasons.append("negated_without: inserted 'not' scopes over a 'without' phrase")
    if ("sentential_negation_fallback" in item["construction_rules"]
            and item["evidence_key"] in MALFORMED_FALLBACK):
        reasons.append("malformed_fallback: 'It is not the case that' prefixed to a "
                       f"non-sentence; {MALFORMED_FALLBACK[item['evidence_key']]}")
    return reasons


def audit(items: list[dict], controls) -> tuple[list[dict], list[dict]]:
    """Return (flagged rows, reviewed-but-not-flagged C1 items)."""
    flagged, reviewed, reason_by_id = [], [], {}
    for item in items:
        if not item["condition"].startswith(("C1_", "C2_")):
            continue
        bare_text = (controls.normalized_hypothesis(item)
                     if item["factor_attribution"] else item["hypothesis"])
        reasons = flag_reasons(item, bare_text)
        if reasons:
            reason_by_id[item["benchmark_id"]] = "; ".join(reasons)
            flagged.append({
                "row_id": item["benchmark_id"], "row_type": "fixture",
                "benchmark_id": item["benchmark_id"], "condition": item["condition"],
                "evidence_key": item["evidence_key"],
                "expected_label": item["expected_label"],
                "text": item["hypothesis"],
                "reason": reason_by_id[item["benchmark_id"]],
            })
        elif (item["condition"].startswith("C1_")
              and len(NEGATIVE_WORD.findall(bare_text)) > 1):
            reviewed.append(item)
    for row in controls.build_control_rows(items):
        if row["benchmark_id"] in reason_by_id:
            flagged.append({
                "row_id": f"{row['benchmark_id']}::{row['condition']}",
                "row_type": "identity_control",
                "benchmark_id": row["benchmark_id"], "condition": row["condition"],
                "evidence_key": row["evidence_key"],
                "expected_label": row["expected_label"],
                "text": row["hypothesis"], "reason": reason_by_id[row["benchmark_id"]],
            })
    return flagged, reviewed


def load_items() -> list[dict]:
    return [json.loads(line) for line in
            BENCHMARK_PATH.read_text(encoding="utf-8").splitlines() if line.strip()]


def main() -> int:
    items = load_items()
    flagged, reviewed = audit(items, _controls_module())
    with AUDIT_PATH.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(flagged)
    print(f"Wrote {len(flagged)} flagged rows to {AUDIT_PATH}")
    for item in reviewed:
        print(f"reviewed, not flagged: {item['benchmark_id']} {item['evidence_key']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
