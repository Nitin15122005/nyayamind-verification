#!/usr/bin/env python3
"""Re-run all 420 GOLD-01 rows, bare and labelled, on a pinned DeBERTa revision.

Scoring goes through the production NLIVerifier.verify(), one pair at a time;
only model loading differs, so that model and tokenizer come from one exact
commit. Provenance is stored on every prediction row rather than in a header so
that reproduce_gold01_cluster_statistics.py can read the files unchanged.

Also writes an agreement report against the saved, unpinned predictions.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import platform
import random
import sys
from importlib.metadata import version
from pathlib import Path

_PROTOTYPE_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(_PROTOTYPE_ROOT.parent.parent))
sys.path.insert(0, str(_PROTOTYPE_ROOT))

import yaml

from src.verifier import NLIVerifier, format_premise

MODEL_REVISION = "6f5cf0a2b59cabb106aca4c287eed12e357e90eb"
SEED = 42
FRAMINGS = ("bare", "labeled")
N_ROWS = 420
LIBRARIES = ("torch", "transformers", "tokenizers", "sentencepiece", "numpy",
             "huggingface-hub", "safetensors", "PyYAML")


def sha256_text(path: Path) -> str:
    """SHA-256 with LF line endings, so Windows and Linux checkouts agree."""
    return hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def load_jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()
            if line.strip()]


class PinnedVerifier(NLIVerifier):
    """NLIVerifier whose model and tokenizer both come from one commit."""

    def __init__(self, revision: str, **kwargs):
        super().__init__(device="cpu", **kwargs)
        self.revision = revision
        self.resolved: dict = {}

    def load(self) -> None:
        import torch
        from transformers import AutoModelForSequenceClassification, AutoTokenizer
        from transformers.utils import cached_file

        self._tokenizer = AutoTokenizer.from_pretrained(self.model_id, revision=self.revision)
        self._model = AutoModelForSequenceClassification.from_pretrained(
            self.model_id, revision=self.revision, torch_dtype=torch.float32)
        self._model.eval()
        self._id2label_lower = {
            i: label.lower() for i, label in self._model.config.id2label.items()}
        if set(self._id2label_lower.values()) != {"entailment", "neutral", "contradiction"}:
            raise ValueError(f"Unexpected label map: {self._id2label_lower}")

        tokenizer_files = {}
        for name in ("tokenizer_config.json", "spm.model", "tokenizer.json"):
            found = cached_file(self.model_id, name, revision=self.revision,
                                _raise_exceptions_for_missing_entries=False)
            if found:
                tokenizer_files[name] = Path(found)
        weights = None
        for name in ("model.safetensors", "pytorch_model.bin"):
            found = cached_file(self.model_id, name, revision=self.revision,
                                _raise_exceptions_for_missing_entries=False)
            if found:
                weights = Path(found)
                break
        # Hub cache paths are .../snapshots/<commit>/<file>, so the commit each
        # file was actually read from can be checked, not just requested.
        tokenizer_commits = {path.parent.name for path in tokenizer_files.values()}
        self.resolved = {
            "model_revision": self._model.config._commit_hash,
            "tokenizer_revision": (tokenizer_commits.pop()
                                   if len(tokenizer_commits) == 1 else None),
            "weights_file": weights.name if weights else None,
            "weights_sha256": sha256_file(weights) if weights else None,
            "tokenizer_files_sha256": {
                name: sha256_file(path) for name, path in tokenizer_files.items()},
        }
        for field in ("model_revision", "tokenizer_revision"):
            if self.resolved[field] != self.revision:
                raise RuntimeError(
                    f"{field} resolved to {self.resolved[field]}, expected {self.revision}")


def score(items: list[dict], verifier: PinnedVerifier, framing: str,
          provenance: dict) -> list[dict]:
    rows = []
    for item in items:
        premise = format_premise(
            item["evidence_text"], framing=framing,
            provision_type=item.get("provision_type"),
            provision_number=item.get("provision_number"),
            act=item.get("act_name"))
        result = verifier.verify(premise, item["hypothesis"])
        rows.append({
            "benchmark_id": item["benchmark_id"],
            "evidence_key": item["evidence_key"],
            "condition": item["condition"],
            "expected_label": item["expected_label"],
            "predicted_label": result.label,
            "correct": result.label == item["expected_label"],
            "confidence": result.confidence,
            "sub_reason": result.sub_reason,
            "raw_scores": result.raw_scores,
            "factor_attribution": item["factor_attribution"],
            "factor_paraphrase": item["factor_paraphrase"],
            "verifier_model": result.verifier_model,
            "premise_framing": framing,
            "premise": premise,
            "hypothesis": item["hypothesis"],
            "evidence_text": item["evidence_text"],
            "provenance": provenance,
        })
    return rows


def compare(old: list[dict], new: list[dict]) -> dict:
    """Per-example agreement. Raises unless both files score the same inputs."""
    old_by_id = {row["benchmark_id"]: row for row in old}
    new_by_id = {row["benchmark_id"]: row for row in new}
    if len(old_by_id) != len(old) or len(new_by_id) != len(new):
        raise ValueError("Duplicate benchmark_id")
    if old_by_id.keys() != new_by_id.keys():
        raise ValueError("Old and new predictions cover different rows")
    changed, score_gaps, argmax_changes = [], [], []
    for key in sorted(new_by_id):
        before, after = old_by_id[key], new_by_id[key]
        for field in ("premise", "hypothesis", "expected_label", "premise_framing"):
            if before[field] != after[field]:
                raise ValueError(f"{key}: {field} differs, rows are not comparable")
        score_gaps.append(max(abs(before["raw_scores"][label] - after["raw_scores"][label])
                              for label in after["raw_scores"]))
        if (max(before["raw_scores"], key=before["raw_scores"].get)
                != max(after["raw_scores"], key=after["raw_scores"].get)):
            argmax_changes.append(key)
        if before["predicted_label"] != after["predicted_label"]:
            changed.append({
                "benchmark_id": key, "expected_label": after["expected_label"],
                "old_label": before["predicted_label"], "new_label": after["predicted_label"],
                "old_confidence": before["confidence"], "new_confidence": after["confidence"]})
    return {
        "n": len(new_by_id),
        "n_same_label": len(new_by_id) - len(changed),
        "n_changed_label": len(changed),
        "changed": changed,
        "raw_argmax_changed": argmax_changes,
        "max_abs_score_difference": max(score_gaps),
        "mean_abs_score_difference": sum(score_gaps) / len(score_gaps),
    }


def label_digest(rows: list[dict]) -> str:
    """Hash of (id, label) pairs only; comparable across platforms."""
    return hashlib.sha256("\n".join(
        f"{row['benchmark_id']}\t{row['predicted_label']}"
        for row in sorted(rows, key=lambda row: row["benchmark_id"])
    ).encode("utf-8")).hexdigest()


def main() -> int:
    outputs = _PROTOTYPE_ROOT / "outputs"
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-dir", type=Path, default=outputs / "gold01_pinned")
    args = parser.parse_args()

    import numpy
    import torch

    random.seed(SEED)
    numpy.random.seed(SEED)
    torch.manual_seed(SEED)
    torch.use_deterministic_algorithms(True)

    benchmark = outputs / "controlled_verifier_benchmark.jsonl"
    config_path = _PROTOTYPE_ROOT / "config/prototype.yaml"
    settings = yaml.safe_load(config_path.read_text(encoding="utf-8"))["verification"]
    items = load_jsonl(benchmark)
    if len(items) != N_ROWS:
        raise ValueError(f"Expected {N_ROWS} GOLD-01 rows, found {len(items)}")

    verifier = PinnedVerifier(
        revision=MODEL_REVISION, model_id=settings["model_id"],
        confidence_threshold=float(settings["confidence_threshold"]),
        max_sequence_length=int(settings["max_sequence_length"]))
    verifier.load()
    provenance = {
        "model_id": verifier.model_id,
        "requested_revision": MODEL_REVISION,
        **verifier.resolved,
        "confidence_threshold": verifier.confidence_threshold,
        "max_sequence_length": verifier.max_sequence_length,
        "seed": SEED,
        "device": "cpu",
        "dtype": "float32",
        "batch_size": 1,
        "torch_num_threads": torch.get_num_threads(),
        "python": platform.python_version(),
        "platform": platform.platform(),
        "libraries": {name: version(name) for name in LIBRARIES},
        "input_sha256_lf": {
            path.relative_to(_PROTOTYPE_ROOT).as_posix(): sha256_text(path)
            for path in (benchmark, config_path, _PROTOTYPE_ROOT / "src/verifier.py",
                         Path(__file__).resolve())},
    }

    args.output_dir.mkdir(parents=True, exist_ok=True)
    agreement = {"provenance": provenance, "arms": {}}
    for framing in FRAMINGS:
        rows = score(items, verifier, framing, provenance)
        path = args.output_dir / f"gold01_pinned_{framing}_results.jsonl"
        path.write_bytes("".join(
            json.dumps(row, ensure_ascii=False) + "\n" for row in rows).encode("utf-8"))
        old_path = outputs / f"gold01_{framing}_results.jsonl"
        agreement["arms"][framing] = {
            "old_predictions": old_path.name,
            "old_predictions_sha256_lf": sha256_text(old_path),
            "new_predictions": path.name,
            "new_predictions_sha256": sha256_file(path),
            "new_label_digest": label_digest(rows),
            **compare(load_jsonl(old_path), rows),
        }
    (args.output_dir / "gold01_pinned_agreement.json").write_text(
        json.dumps(agreement, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(agreement, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
