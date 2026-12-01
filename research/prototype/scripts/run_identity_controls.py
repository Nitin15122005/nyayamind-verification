#!/usr/bin/env python3
"""Run discriminative statutory-identity controls on attribution-bearing GOLD-01 rows.

All arms use the same frozen source rows, statutory text, verifier checkpoint,
confidence threshold, and deterministic inference path. The model revision is
pinned below; it is NOT claimed to reproduce the unpinned September 2026 run.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
from collections import defaultdict
from pathlib import Path
import sys

_PROTOTYPE_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(_PROTOTYPE_ROOT.parent.parent))
sys.path.insert(0, str(_PROTOTYPE_ROOT))

import yaml

from src.claim_parser import normalize_act
from src.data_loader import EvidenceRecord, load_usable_evidence
from src.verifier import (
    ENTAILED, CONTRADICTED, NOT_ENOUGH_INFORMATION, format_premise,
)

MODEL_ID = "MoritzLaurer/DeBERTa-v3-base-mnli-fever-anli"
MODEL_REVISION = "6f5cf0a2b59cabb106aca4c287eed12e357e90eb"
SUBSTITUTION_SEED = 42
# Seed strings are fixed so that renaming a condition never changes which
# provisions are drawn. wrong_act_provision was first drawn under its old name.
SUBSTITUTION_SALT = {
    "wrong_same_act_number": "wrong_same_act_number",
    "wrong_act_provision": "wrong_same_number_act",
}
SYNTHETIC_CONDITIONS = ("synthetic_impossible_type",)
LABEL_MAP = {
    "entailment": ENTAILED,
    "contradiction": CONTRADICTED,
    "neutral": NOT_ENOUGH_INFORMATION,
}


def normalized_hypothesis(item: dict) -> str:
    # The fixture builder inserts an optional subsection between the
    # provision number and "of" (e.g. Section 302(1) of ...), but does not
    # serialize subsection as a separate metadata field. Capture that
    # optional citation component while requiring type, number, and Act
    # to match the fixture metadata exactly.
    prefix_pattern = re.compile(
        r"^According to "
        + re.escape(str(item["provision_type"]))
        + r"\s+"
        + re.escape(str(item["provision_number"]))
        + r"(?:\([^)]*\))?\s+of\s+"
        + re.escape(str(item["act_name"]))
        + r",\s+"
    )
    match = prefix_pattern.match(item["hypothesis"])
    if not match:
        raise ValueError(
            f"{item['benchmark_id']}: attribution prefix does not match "
            "the provision metadata; refusing silent normalization"
        )
    normalized = item["hypothesis"][match.end():]
    # The benchmark builder lowercases the first character after the
    # attribution comma. Restore sentence-initial casing so the normalized
    # hypothesis is text-identical to its canonical evidence/paraphrase.
    return normalized[:1].upper() + normalized[1:]


def load_evidence_pool() -> list[EvidenceRecord]:
    """The 59 audited statute records GOLD-01 was built from, in stable order."""
    config = yaml.safe_load(
        (_PROTOTYPE_ROOT / "config/prototype.yaml").read_text(encoding="utf-8")
    )
    repo_root = _PROTOTYPE_ROOT.parent.parent
    _, pool = load_usable_evidence(
        repo_root / config["paths"]["canonical_statutes"],
        repo_root / config["paths"]["evidence_audit"],
        set(config["usable_evidence_verdicts"]),
    )
    return sorted(pool, key=lambda record: record.dataset_citation_key)


def _choose(candidates: list[EvidenceRecord], condition: str,
            source_key: str) -> EvidenceRecord | None:
    """Seeded choice keyed on the evidence record, so a verbatim row and its
    paraphrase share one substitute. SHA-256 ranking (not `random`) keeps the
    choice identical across Python versions and platforms."""
    if not candidates:
        return None
    return min(candidates, key=lambda record: hashlib.sha256(
        f"{SUBSTITUTION_SEED}|{SUBSTITUTION_SALT[condition]}|{source_key}|"
        f"{record.dataset_citation_key}".encode("utf-8")
    ).hexdigest())


def same_act_substitute(item: dict, pool: list[EvidenceRecord]) -> EvidenceRecord | None:
    """A different audited provision of the same Act; None if the pool has none."""
    act_norm = normalize_act(item["act_name"])
    return _choose(
        [r for r in pool if r.act_norm == act_norm
         and (r.provision_type, str(r.provision_number))
         != (item["provision_type"], str(item["provision_number"]))],
        "wrong_same_act_number", item["evidence_key"],
    )


def different_act_substitute(item: dict, pool: list[EvidenceRecord]) -> EvidenceRecord | None:
    """An audited provision of another Act, with its own correct type and number."""
    act_norm = normalize_act(item["act_name"])
    return _choose(
        [r for r in pool if r.act_norm != act_norm],
        "wrong_act_provision", item["evidence_key"],
    )


def wrong_type(provision_type: str) -> str:
    choices = ("Section", "Article", "Rule")
    return next(value for value in choices if value.lower() != provision_type.lower())


def build_control_rows(items: list[dict],
                       pool: list[EvidenceRecord] | None = None) -> list[dict]:
    """Create paired conditions; identity challenges target ENTAILED source rows.

    A substitution condition is omitted for a source row when the audited pool
    holds no valid substitute; see `unavailable_substitutions`.
    """
    if pool is None:
        pool = load_evidence_pool()
    rows = []
    for item in items:
        if not item.get("factor_attribution"):
            continue
        ptype = item["provision_type"]
        number = str(item["provision_number"])
        act = item["act_name"]
        evidence = item["evidence_text"]
        original = item["hypothesis"]
        normalized = normalized_hypothesis(item)
        source_label = item["expected_label"]

        variants = [
            ("bare_original", evidence, original, source_label,
             "Original GOLD-01 target; citation-bearing hypothesis and bare text premise."),
            ("bare_hypothesis_normalized", evidence, normalized, source_label,
             "Tests whether removing the citation phrase alone resolves the bare-premise mismatch."),
            ("labelled_original",
             format_premise(evidence, "labeled", ptype, number, act),
             original, source_label,
             "Reproduces labelled premise framing on the same attribution-bearing rows."),
            ("labelled_hypothesis_normalized",
             format_premise(evidence, "labeled", ptype, number, act),
             normalized, source_label,
             "Tests whether identity in both strings is redundant after hypothesis normalization."),
        ]
        # Wrong-identity and identity-only controls have unambiguous expected
        # labels on ENTAILED source rows. On CONTRADICTED source rows, changing
        # the premise's identity makes the text no longer evidence for the
        # cited provision, so forcing CONTRADICTED would conflate source
        # identity with the proposition's textual polarity.
        substitutes = {}
        if source_label == ENTAILED:
            for condition, substitute, rationale in (
                ("wrong_same_act_number", same_act_substitute(item, pool),
                 "Premise identity changes to another audited provision of the same Act; text is unchanged."),
                ("wrong_act_provision", different_act_substitute(item, pool),
                 "Premise identity changes to an audited provision of another Act; text is unchanged."),
            ):
                if substitute is not None:
                    identity = (substitute.provision_type,
                                str(substitute.provision_number), substitute.act)
                    variants.append((
                        condition, format_premise(evidence, "labeled", *identity),
                        original, NOT_ENOUGH_INFORMATION, rationale,
                    ))
                    substitutes[condition] = (identity, substitute.dataset_citation_key)
            synthetic = (wrong_type(ptype), number, act)
            substitutes["synthetic_impossible_type"] = (synthetic, None)
            variants.extend([
                ("synthetic_impossible_type",
                 format_premise(evidence, "labeled", *synthetic),
                 original, NOT_ENOUGH_INFORMATION,
                 "Synthetic: provision type changes to one the Act does not use, so the "
                 "identity does not exist; text and number are unchanged."),
                ("identity_only",
                 f"{ptype} {number} of {act}",
                 original, NOT_ENOUGH_INFORMATION,
                 "Identity metadata without statutory text should not establish the operative proposition."),
            ])
        for condition, premise, hypothesis, expected, rationale in variants:
            identity, substitute_key = substitutes.get(condition, (None, None))
            rows.append({
                "benchmark_id": item["benchmark_id"],
                "evidence_key": item["evidence_key"],
                "source_condition": item["condition"],
                "condition": condition,
                "expected_label": expected,
                "source_expected_label": source_label,
                "premise": premise,
                "hypothesis": hypothesis,
                "original_hypothesis": original,
                "provision_type": ptype,
                "provision_number": number,
                "act_name": act,
                "substituted_provision_type": identity[0] if identity else None,
                "substituted_provision_number": identity[1] if identity else None,
                "substituted_act_name": identity[2] if identity else None,
                "substituted_evidence_key": substitute_key,
                "synthetic_identity": condition in SYNTHETIC_CONDITIONS,
                "rationale": rationale,
            })
    return rows


def unavailable_substitutions(items: list[dict], pool: list[EvidenceRecord]) -> list[dict]:
    """ENTAILED attributed rows that have no valid substitute, per condition."""
    return [
        {"benchmark_id": item["benchmark_id"], "evidence_key": item["evidence_key"],
         "condition": condition, "reason": "no eligible provision in the audited pool"}
        for item in items
        if item.get("factor_attribution") and item["expected_label"] == ENTAILED
        for condition, choose in (
            ("wrong_same_act_number", same_act_substitute),
            ("wrong_act_provision", different_act_substitute),
        )
        if choose(item, pool) is None
    ]


def label_order(id2label: dict) -> dict[int, str]:
    """Output index -> lower-case NLI label, as declared by the model's config."""
    order = {int(index): str(label).lower() for index, label in id2label.items()}
    if len(order) != len(LABEL_MAP) or set(order.values()) != set(LABEL_MAP):
        raise ValueError(f"Unexpected checkpoint label map: {order}")
    return order


def tokenizer_commit(model_id: str, revision: str) -> str:
    """Commit the tokenizer was read from: Hub caches use .../snapshots/<commit>/."""
    from transformers.utils import cached_file
    return Path(cached_file(model_id, "tokenizer_config.json", revision=revision)).parent.name


def require_revision(part: str, resolved: str | None, pinned: str) -> None:
    if resolved != pinned:
        raise RuntimeError(f"{part} resolved to revision {resolved}, pinned {pinned}")


def resolve_pin(model_id: str, revision: str | None) -> str:
    """DeBERTa defaults to its pin; any other model must name a full commit SHA."""
    if revision is None:
        if model_id != MODEL_ID:
            raise ValueError(f"--revision is required for {model_id}")
        revision = MODEL_REVISION
    if not re.fullmatch(r"[0-9a-f]{40}", revision):
        raise ValueError(f"revision must be a full commit SHA, got {revision!r}")
    return revision


def score_rows(rows: list[dict], model_id: str, revision: str,
               threshold: float, max_length: int, device: str,
               batch_size: int) -> list[dict]:
    import torch
    from transformers import AutoModelForSequenceClassification, AutoTokenizer

    dtype = torch.float32 if device == "cpu" else torch.float16
    tokenizer = AutoTokenizer.from_pretrained(model_id, revision=revision)
    model = AutoModelForSequenceClassification.from_pretrained(
        model_id, revision=revision, torch_dtype=dtype
    ).to(device)
    model.eval()
    require_revision("model", getattr(model.config, "_commit_hash", None), revision)
    require_revision("tokenizer", tokenizer_commit(model_id, revision), revision)
    id2label = label_order(model.config.id2label)
    print(f"Loaded {model_id}: model and tokenizer at revision {revision}; "
          f"label order {id2label}", flush=True)

    for start in range(0, len(rows), batch_size):
        batch = rows[start:start + batch_size]
        encoded = tokenizer(
            [r["premise"] for r in batch],
            [r["hypothesis"] for r in batch],
            truncation=False,
            padding=True,
            return_tensors="pt",
        )
        if encoded["input_ids"].shape[1] > max_length:
            too_long = [
                batch[i]["benchmark_id"]
                for i in range(len(batch))
                if len(tokenizer(batch[i]["premise"], batch[i]["hypothesis"],
                                 truncation=False)["input_ids"]) > max_length
            ]
            raise ValueError(f"NLI input exceeds {max_length} tokens: {too_long}")
        encoded = {key: value.to(device) for key, value in encoded.items()}
        with torch.no_grad():
            probs = torch.softmax(model(**encoded).logits, dim=-1).cpu().tolist()
        for row, values in zip(batch, probs):
            raw = {id2label[i]: float(values[i]) for i in range(len(values))}
            top = max(raw, key=raw.get)
            confidence = raw[top]
            predicted = (LABEL_MAP[top] if confidence >= threshold
                         else NOT_ENOUGH_INFORMATION)
            row.update({
                "predicted_label": predicted,
                "confidence": confidence,
                "raw_scores": raw,
                "correct": predicted == row["expected_label"],
                "verifier_model": model_id,
                "model_revision": revision,
                "confidence_threshold": threshold,
                "max_sequence_length": max_length,
                "device": device,
            })
    return rows


def f1_for(label: str, rows: list[dict]) -> float:
    tp = sum(r["expected_label"] == label and r["predicted_label"] == label for r in rows)
    fp = sum(r["expected_label"] != label and r["predicted_label"] == label for r in rows)
    fn = sum(r["expected_label"] == label and r["predicted_label"] != label for r in rows)
    return 2 * tp / (2 * tp + fp + fn) if 2 * tp + fp + fn else 0.0


def summarize(rows: list[dict]) -> dict:
    by_condition = defaultdict(list)
    for row in rows:
        by_condition[row["condition"]].append(row)
    summary = {}
    for condition, group in sorted(by_condition.items()):
        summary[condition] = {
            "n": len(group),
            "accuracy": sum(r["correct"] for r in group) / len(group),
            "macro_f1": sum(f1_for(label, group) for label in
                            (ENTAILED, CONTRADICTED, NOT_ENOUGH_INFORMATION)) / 3,
            "predicted_counts": {
                label: sum(r["predicted_label"] == label for r in group)
                for label in (ENTAILED, CONTRADICTED, NOT_ENOUGH_INFORMATION)
            },
            "expected_counts": {
                label: sum(r["expected_label"] == label for r in group)
                for label in (ENTAILED, CONTRADICTED, NOT_ENOUGH_INFORMATION)
            },
        }
    return summary


def load_flagged_ids(path: Path) -> set[str]:
    """GOLD-01 row IDs flagged by scripts/audit_negation.py (text-only audit)."""
    with path.open(encoding="utf-8", newline="") as handle:
        return {row["benchmark_id"] for row in csv.DictReader(handle)
                if row["decision"] == "flag"}


def summarize_both(rows: list[dict], flagged: set[str]) -> dict:
    """Primary summary on all rows, plus the sensitivity summary without flagged rows."""
    return {
        "conditions": summarize(rows),
        "sensitivity_excluding_negation_flagged": summarize(
            [row for row in rows if row["benchmark_id"] not in flagged]),
    }


def main() -> int:
    root = Path(__file__).resolve().parent.parent
    parser = argparse.ArgumentParser()
    parser.add_argument("--benchmark", type=Path,
                        default=root / "outputs/controlled_verifier_benchmark.jsonl")
    parser.add_argument("--output-dir", type=Path, default=root / "outputs/identity_controls")
    parser.add_argument("--negation-audit", type=Path,
                        default=root.parent / "paper/negation_audit.csv")
    parser.add_argument("--device", choices=("cpu", "cuda"), default="cpu")
    parser.add_argument("--batch-size", type=int, default=8)
    parser.add_argument("--model-id", default=MODEL_ID)
    parser.add_argument("--revision", default=None,
                        help="Full commit SHA; defaults to the pin for the default model")
    args = parser.parse_args()
    try:
        revision = resolve_pin(args.model_id, args.revision)
    except ValueError as exc:
        parser.error(str(exc))

    config = yaml.safe_load((root / "config/prototype.yaml").read_text(encoding="utf-8"))
    items = [json.loads(line) for line in args.benchmark.read_text(encoding="utf-8").splitlines()
             if line.strip()]
    flagged = load_flagged_ids(args.negation_audit)
    pool = load_evidence_pool()
    rows = build_control_rows(items, pool)
    if not rows:
        raise ValueError("No attribution-bearing benchmark items found")
    verification = config["verification"]
    scored = score_rows(
        rows, args.model_id, revision,
        float(verification["confidence_threshold"]),
        int(verification["max_sequence_length"]), args.device, args.batch_size,
    )
    args.output_dir.mkdir(parents=True, exist_ok=True)
    predictions_path = args.output_dir / "identity_controls_predictions.jsonl"
    with predictions_path.open("w", encoding="utf-8") as handle:
        for row in scored:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")
    source_items = {
        r["benchmark_id"]: r for r in items if r.get("factor_attribution")
    }
    source_condition_counts = defaultdict(int)
    source_label_counts = defaultdict(int)
    for source in source_items.values():
        source_condition_counts[source["condition"]] += 1
        source_label_counts[source["expected_label"]] += 1

    report = {
        "experiment": "GOLD-01 statutory identity discriminative controls",
        "benchmark_path": str(args.benchmark),
        "benchmark_sha256": hashlib.sha256(args.benchmark.read_bytes()).hexdigest(),
        "n_source_items": len(source_items),
        "source_items_by_condition": dict(sorted(source_condition_counts.items())),
        "source_items_by_expected_label": dict(sorted(source_label_counts.items())),
        "n_scored_pairs": len(scored),
        "model_id": args.model_id,
        "model_revision": revision,
        "confidence_threshold": float(verification["confidence_threshold"]),
        "max_sequence_length": int(verification["max_sequence_length"]),
        "device": args.device,
        "expected_label_policy": {
            "wrong_identity_on_entailment": "NOT_ENOUGH_INFORMATION",
            "wrong_identity_on_contradiction": "not constructed",
            "identity_only": "NOT_ENOUGH_INFORMATION",
        },
        "substitution_seed": SUBSTITUTION_SEED,
        "substitution_pool_size": len(pool),
        "synthetic_conditions": list(SYNTHETIC_CONDITIONS),
        "unavailable_substitutions": unavailable_substitutions(items, pool),
        "negation_audit_path": str(args.negation_audit),
        "negation_audit_sha256": hashlib.sha256(args.negation_audit.read_bytes()).hexdigest(),
        "negation_flagged_benchmark_ids": sorted(flagged),
        **summarize_both(scored, flagged),
        "interpretation_warning": (
            "Constructed benchmark, not lawyer-annotated natural claims. "
            "Wrong-identity conditions retain the source statutory text while "
            "changing only its typed identity metadata. The expected-label policy "
            "is an explicit operational NLI target, not an independent legal ruling."
        ),
    }
    report_path = args.output_dir / "identity_controls_report.json"
    report_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
