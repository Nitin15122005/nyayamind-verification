from __future__ import annotations

import copy
import importlib.util
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location(
    "run_gold01_pinned", ROOT / "scripts" / "run_gold01_pinned.py")
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


def saved(framing):
    return module.load_jsonl(ROOT / "outputs" / f"gold01_{framing}_results.jsonl")


@pytest.mark.parametrize("framing", module.FRAMINGS)
def test_saved_predictions_agree_with_themselves(framing):
    rows = saved(framing)
    result = module.compare(rows, copy.deepcopy(rows))
    assert (result["n"], result["n_changed_label"]) == (module.N_ROWS, 0)
    assert result["max_abs_score_difference"] == 0


def test_changed_label_is_listed_with_both_labels():
    old, new = saved("bare"), saved("bare")
    target = next(row for row in new if row["predicted_label"] == "ENTAILED")
    target["predicted_label"] = "CONTRADICTED"
    result = module.compare(old, new)
    assert result["n_changed_label"] == 1
    assert result["changed"][0]["benchmark_id"] == target["benchmark_id"]
    assert result["changed"][0]["old_label"] == "ENTAILED"
    assert result["changed"][0]["new_label"] == "CONTRADICTED"


def test_different_inputs_are_refused():
    old, new = saved("bare"), saved("bare")
    new[0]["premise"] += " changed"
    with pytest.raises(ValueError, match="premise differs"):
        module.compare(old, new)
    with pytest.raises(ValueError, match="different rows"):
        module.compare(old, saved("bare")[1:])


def test_label_digest_ignores_row_order_and_scores():
    rows = saved("labeled")
    shuffled = list(reversed(copy.deepcopy(rows)))
    for row in shuffled:
        row["confidence"] = 0
    assert module.label_digest(rows) == module.label_digest(shuffled)
