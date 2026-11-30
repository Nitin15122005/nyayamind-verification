#!/usr/bin/env python3
"""Audit GOLD-01 negated rows (C1, C2) for double or ungrammatical negation.

Writes research/paper/negation_audit.csv: every flagged fixture row and every
identity-control row derived from one (decision "flag"), then borderline rows
reviewed against the same rules and left in (decision "not_flag"). Uses text
only (no model, no predictions) and changes no label or fixture text.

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
          "expected_label", "text", "decision", "reason")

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

_SCOPE = ("not_flag: one inserted 'not' with no second negative, no 'without' in its "
          "scope, and a complete sentence. The universal makes the scope of 'not' "
          "ambiguous (none / not all), but both readings contradict the source")
_ANY = ("not_flag: one inserted 'not' with no second negative in its clause, no "
        "'without' in its scope, and a complete sentence. 'Any ... may not' is awkward "
        "but its reading (none may) contradicts the source")
# Borderline rows judged by hand against the three rules above; none is met.
REVIEWED_NOT_FLAGGED = {
    "Article 19 in Constitution of India": _SCOPE,
    "Article 226 in Constitution of India": _SCOPE,
    "Article 227 in Constitution of India": _SCOPE,
    "Section 34 in The Indian Penal Code, 1860": _SCOPE,
    "Section 66 in The Income Tax Act, 1961": _SCOPE,
    "Section 164 in The Code of Criminal Procedure, 1973": _ANY,
    "Section 18 in The Land Acquisition Act, 1894": _ANY,
    "Section 302 in The Code of Criminal Procedure, 1973": _ANY,
    "Section 10 in The Income Tax Act, 1961":
        "not_flag: the edit removed the only operative 'not', so there is no inserted "
        "'not' and no double negation; the sentence is complete. The retained heading "
        "('Incomes not included in total income') conflicts with the edited clause, an "
        "internal inconsistency the rules do not cover",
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
    """Return (audit rows, C1 items with several negatives that are not flagged)."""
    flagged, reviewed, reason_by_id, left_in = [], [], {}, {}
    for item in items:
        if not item["condition"].startswith(("C1_", "C2_")):
            continue
        bare_text = (controls.normalized_hypothesis(item)
                     if item["factor_attribution"] else item["hypothesis"])
        reasons = flag_reasons(item, bare_text)
        if not reasons and item["evidence_key"] in REVIEWED_NOT_FLAGGED:
            left_in[item["benchmark_id"]] = REVIEWED_NOT_FLAGGED[item["evidence_key"]]
        if reasons:
            reason_by_id[item["benchmark_id"]] = "; ".join(reasons)
            flagged.append({
                "row_id": item["benchmark_id"], "row_type": "fixture",
                "benchmark_id": item["benchmark_id"], "condition": item["condition"],
                "evidence_key": item["evidence_key"],
                "expected_label": item["expected_label"],
                "text": item["hypothesis"], "decision": "flag",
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
                "text": row["hypothesis"], "decision": "flag",
                "reason": reason_by_id[row["benchmark_id"]],
            })
    return flagged + _left_in_rows(items, controls, left_in), reviewed


def _left_in_rows(items: list[dict], controls, left_in: dict[str, str]) -> list[dict]:
    rows = [(item["benchmark_id"], "fixture", item) for item in items
            if item["benchmark_id"] in left_in]
    rows += [(f"{row['benchmark_id']}::{row['condition']}", "identity_control", row)
             for row in controls.build_control_rows(items)
             if row["benchmark_id"] in left_in]
    return [{"row_id": row_id, "row_type": row_type, "benchmark_id": row["benchmark_id"],
             "condition": row["condition"], "evidence_key": row["evidence_key"],
             "expected_label": row["expected_label"], "text": row["hypothesis"],
             "decision": "not_flag", "reason": left_in[row["benchmark_id"]]}
            for row_id, row_type, row in rows]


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
    print(f"Wrote {sum(r['decision'] == 'flag' for r in flagged)} flag and "
          f"{sum(r['decision'] == 'not_flag' for r in flagged)} not_flag rows to {AUDIT_PATH}")
    for item in reviewed:
        print(f"reviewed, not flagged: {item['benchmark_id']} {item['evidence_key']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
