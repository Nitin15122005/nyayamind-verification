#!/usr/bin/env python3
"""Run discriminative statutory-identity controls on attribution-bearing GOLD-01 rows.

All arms use the same frozen source rows, statutory text, verifier checkpoint,
confidence threshold, and deterministic inference path. The model revision is
pinned below; it is NOT claimed to reproduce the unpinned September 2026 run.
"""
from __future__ import annotations

import argparse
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

from src.verifier import (
    ENTAILED, CONTRADICTED, NOT_ENOUGH_INFORMATION, format_premise,
)

MODEL_REVISION = "6f5cf0a2b59cabb106aca4c287eed12e357e90eb"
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
        + r"\\s+"
        + re.escape(str(item["provision_number"]))
        + r"(?:\\([^)]*\\))?\\s+of\\s+"
        + re.escape(str(item["act_name"]))
        + r",\\s+"
    )
    match = prefix_pattern.match(item["hypothesis"])
    if not match:
        raise ValueError(
            f"{item['benchmark_id']}: attribution prefix does not match "
            "the provision metadata; refusing silent normalization"
        )
    normalized = item["hypothesis"][match.end():]\n    # The benchmark builder lowercases the first character after the\n    # attribution comma. Restore sentence-initial casing so the normalized\n    # hypothesis is text-identical to its canonical evidence/paraphrase.\n    return normalized[:1].upper() + normalized[1:]


def wrong_number(number: str) -> str:
    import re
    match = re.match(r"^(\d+)(.*)$", str(number))
    if match:
        return f"{int(match.group(1)) + 1}{match.group(2)}"
    return f"{number}X"


def wrong_act(act: str) -> str:
    return ("The Indian Penal Code, 1860"
            if act.strip().lower() != "the indian penal code, 1860"
            else "Constitution of India")


def wrong_type(provision_type: str) -> str:
    choices = ("Section", "Article", "Rule")
    return next(value for value in choices if value.lower() != provision_type.lower())


def build_control_rows(items: list[dict]) -> list[dict]:
    """Create paired conditions; identity challenges target ENTAILED source rows."""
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
        if source_label == ENTAILED:
            variants.extend([
                ("wrong_same_act_number",
                 format_premise(evidence, "labeled", ptype, wrong_number(number), act),
                 original, NOT_ENOUGH_INFORMATION,
                 "Premise identity changes to another number in the same Act; text is unchanged."),
                ("wrong_same_number_act",
                 format_premise(evidence, "labeled", ptype, number, wrong_act(act)),
                 original, NOT_ENOUGH_INFORMATION,
                 "Premise identity changes to another Act; text is unchanged."),
                ("wrong_provision_type",
                 format_premise(evidence, "labeled", wrong_type(ptype), number, act),
                 original, NOT_ENOUGH_INFORMATION,
                 "Premise provision type changes; text and number are unchanged."),
                ("identity_only",
                 f"{ptype} {number} of {act}",
                 original, NOT_ENOUGH_INFORMATION,
                 "Identity metadata without statutory text should not establish the operative proposition."),
            ])
        for condition, premise, hypothesis, expected, rationale in variants:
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
                "rationale": rationale,
            })
    return rows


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
    id2label = {int(k): str(v).lower() for k, v in model.config.id2label.items()}
    if set(id2label.values()) != set(LABEL_MAP):
        raise ValueError(f"Unexpected checkpoint label map: {id2label}")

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


def main() -> int:
    root = Path(__file__).resolve().parent.parent
    parser = argparse.ArgumentParser()
    parser.add_argument("--benchmark", type=Path,
                        default=root / "outputs/controlled_verifier_benchmark.jsonl")
    parser.add_argument("--output-dir", type=Path, default=root / "outputs/identity_controls")
    parser.add_argument("--device", choices=("cpu", "cuda"), default="cpu")
    parser.add_argument("--batch-size", type=int, default=8)
    parser.add_argument("--revision", default=MODEL_REVISION)
    args = parser.parse_args()

    config = yaml.safe_load((root / "config/prototype.yaml").read_text(encoding="utf-8"))
    items = [json.loads(line) for line in args.benchmark.read_text(encoding="utf-8").splitlines()
             if line.strip()]
    rows = build_control_rows(items)
    if not rows:
        raise ValueError("No attribution-bearing benchmark items found")
    verification = config["verification"]
    scored = score_rows(
        rows, config["verification"]["model_id"], args.revision,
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
        "model_id": config["verification"]["model_id"],
        "model_revision": args.revision,
        "confidence_threshold": float(verification["confidence_threshold"]),
        "max_sequence_length": int(verification["max_sequence_length"]),
        "device": args.device,
        "expected_label_policy": {
            "wrong_identity_on_entailment": "NOT_ENOUGH_INFORMATION",
            "wrong_identity_on_contradiction": "CONTRADICTED (textual contradiction remains)",
            "identity_only": "NOT_ENOUGH_INFORMATION",
        },
        "conditions": summarize(scored),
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
