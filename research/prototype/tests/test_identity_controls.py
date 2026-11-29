from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "run_identity_controls.py"
sys.path.insert(0, str(ROOT))
spec = importlib.util.spec_from_file_location("run_identity_controls", SCRIPT)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


def item(condition="E2_verbatim_attributed", expected="ENTAILED"):
    return {
        "benchmark_id": "gold01_test",
        "evidence_key": "Section 302 in IPC",
        "condition": condition,
        "factor_attribution": True,
        "provision_type": "Section",
        "provision_number": "302",
        "act_name": "The Indian Penal Code, 1860",
        "evidence_text": "Whoever commits murder shall be punished with death.",
        "hypothesis": "According to Section 302 of The Indian Penal Code, 1860, "
                      "whoever commits murder shall be punished with death.",
        "expected_label": expected,
    }


def test_hypothesis_normalization_removes_only_exact_citation_prefix():
    source = item()
    assert module.normalized_hypothesis(source) == (
        "whoever commits murder shall be punished with death."
    )


def test_hypothesis_normalization_refuses_metadata_prefix_mismatch():
    source = item()
    source["hypothesis"] = "According to Section 303 of IPC, claim."
    try:
        module.normalized_hypothesis(source)
    except ValueError as exc:
        assert "prefix does not match" in str(exc)
    else:
        raise AssertionError("mismatched citation prefix was silently accepted")


def test_control_builder_creates_eight_conditions_per_attributed_source():
    rows = module.build_control_rows([item()])
    assert len(rows) == 8
    conditions = {row["condition"] for row in rows}
    assert conditions == {
        "bare_original", "bare_hypothesis_normalized", "labelled_original",
        "labelled_hypothesis_normalized", "wrong_same_act_number",
        "wrong_same_number_act", "wrong_provision_type", "identity_only",
    }


def test_wrong_identity_entailment_targets_are_nei_and_are_not_applied_to_contradictions():
    rows = module.build_control_rows([item()])
    by_condition = {row["condition"]: row for row in rows}
    for name in ("wrong_same_act_number", "wrong_same_number_act", "wrong_provision_type"):
        assert by_condition[name]["expected_label"] == module.NOT_ENOUGH_INFORMATION
    assert by_condition["identity_only"]["expected_label"] == module.NOT_ENOUGH_INFORMATION

    contradiction = module.build_control_rows([item(expected="CONTRADICTED")])
    assert {row["condition"] for row in contradiction} == {
        "bare_original", "bare_hypothesis_normalized",
        "labelled_original", "labelled_hypothesis_normalized",
    }

def test_hypothesis_normalization_handles_builder_optional_subsection():
    source = item()
    source["hypothesis"] = (
        "According to Section 302(1) of The Indian Penal Code, 1860, "
        "whoever commits murder shall be punished with death."
    )
    assert module.normalized_hypothesis(source) == (
        "whoever commits murder shall be punished with death."
    )


def test_hypothesis_normalization_still_rejects_wrong_act_name():
    source = item()
    source["hypothesis"] = (
        "According to Section 302 of The Indian Evidence Act, "
        "whoever commits murder shall be punished with death."
    )
    try:
        module.normalized_hypothesis(source)
    except ValueError as exc:
        assert "prefix does not match" in str(exc)
    else:
        raise AssertionError("wrong Act prefix was silently normalized")
