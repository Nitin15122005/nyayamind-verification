from __future__ import annotations

import csv
import importlib.util
import json
import re
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "run_identity_controls.py"
sys.path.insert(0, str(ROOT))
spec = importlib.util.spec_from_file_location("run_identity_controls", SCRIPT)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
audit_spec = importlib.util.spec_from_file_location(
    "audit_negation", ROOT / "scripts" / "audit_negation.py")
audit_module = importlib.util.module_from_spec(audit_spec)
audit_spec.loader.exec_module(audit_module)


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
                      "Whoever commits murder shall be punished with death.",
        "expected_label": expected,
    }


def test_hypothesis_normalization_removes_only_exact_citation_prefix():
    source = item()
    assert module.normalized_hypothesis(source) == (
        "Whoever commits murder shall be punished with death."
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
        "wrong_act_provision", "synthetic_impossible_type", "identity_only",
    }


def test_wrong_identity_entailment_targets_are_nei_and_are_not_applied_to_contradictions():
    rows = module.build_control_rows([item()])
    by_condition = {row["condition"]: row for row in rows}
    for name in ("wrong_same_act_number", "wrong_act_provision", "synthetic_impossible_type"):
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
        "Whoever commits murder shall be punished with death."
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


BARE_PAIR = {
    "E2_verbatim_attributed": "E1_verbatim",
    "E4_paraphrase_attributed": "E3_paraphrase_bare",
    "C2_negated_attributed": "C1_negated_bare",
}


def fixture_items():
    path = ROOT / "outputs" / "controlled_verifier_benchmark.jsonl"
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()
            if line.strip()]


def test_every_normalized_hypothesis_equals_its_paired_bare_hypothesis():
    items = fixture_items()
    bare = {(row["evidence_key"], row["condition"]): row["hypothesis"] for row in items}
    attributed = [row for row in items if row["factor_attribution"]]
    assert len(attributed) == 151
    mismatches = [
        row["benchmark_id"] for row in attributed
        if module.normalized_hypothesis(row).encode("utf-8")
        != bare[(row["evidence_key"], BARE_PAIR[row["condition"]])].encode("utf-8")
    ]
    assert mismatches == []


def substituted_rows(condition):
    return [row for row in module.build_control_rows(fixture_items())
            if row["condition"] == condition]


def identity(row, prefix=""):
    names = ("act_name", "provision_type", "provision_number")
    return tuple(row[prefix + name] for name in names)


def pool_by_key():
    return {record.dataset_citation_key: record for record in module.load_evidence_pool()}


def assert_substitute_is_a_real_pool_record(row, pool):
    record = pool[row["substituted_evidence_key"]]
    assert identity(row, "substituted_") == (
        record.act, record.provision_type, str(record.provision_number))
    assert identity(row, "substituted_") != identity(row)
    source = pool[row["evidence_key"]]
    assert row["premise"] == (
        f"{record.provision_type} {record.provision_number} of {record.act}: "
        f"{source.canonical_text.strip()}")
    assert row["expected_label"] == module.NOT_ENOUGH_INFORMATION
    assert row["synthetic_identity"] is False
    return source, record


def test_same_act_substitutes_exist_in_pool_and_differ_from_original():
    pool = pool_by_key()
    rows = substituted_rows("wrong_same_act_number")
    assert len(rows) == 88
    for row in rows:
        source, record = assert_substitute_is_a_real_pool_record(row, pool)
        assert record.act_norm == source.act_norm


def test_different_act_substitutes_exist_in_pool_with_their_own_type():
    pool = pool_by_key()
    rows = substituted_rows("wrong_act_provision")
    assert len(rows) == 92
    for row in rows:
        source, record = assert_substitute_is_a_real_pool_record(row, pool)
        assert record.act_norm != source.act_norm
        assert ((row["substituted_provision_type"] == "Article")
                == (row["substituted_act_name"] == "Constitution of India"))


def test_only_single_provision_acts_lack_a_same_act_substitute():
    missing = module.unavailable_substitutions(fixture_items(), module.load_evidence_pool())
    assert {(row["evidence_key"], row["condition"]) for row in missing} == {
        ("Section 27 in The Arms Act, 1959", "wrong_same_act_number"),
        ("Section 138 in The Negotiable Instruments Act, 1881", "wrong_same_act_number"),
    }
    assert len(missing) == 4


def test_synthetic_type_is_flagged_and_changes_only_the_type():
    pool_identities = {(r.act, r.provision_type, str(r.provision_number))
                       for r in module.load_evidence_pool()}
    rows = substituted_rows("synthetic_impossible_type")
    assert len(rows) == 92
    for row in rows:
        assert row["synthetic_identity"] is True
        assert row["substituted_evidence_key"] is None
        assert row["substituted_provision_type"] != row["provision_type"]
        assert row["substituted_provision_number"] == row["provision_number"]
        assert row["substituted_act_name"] == row["act_name"]
        assert identity(row, "substituted_") not in pool_identities
        assert row["expected_label"] == module.NOT_ENOUGH_INFORMATION


def test_identity_only_rows_expect_nei_and_contain_no_statutory_text():
    pool = pool_by_key()
    rows = substituted_rows("identity_only")
    assert len(rows) == 92
    for row in rows:
        assert row["expected_label"] == module.NOT_ENOUGH_INFORMATION
        assert pool[row["evidence_key"]].canonical_text.strip() not in row["premise"]


def test_substitution_is_deterministic_and_shared_by_verbatim_and_paraphrase():
    items = fixture_items()
    assert module.build_control_rows(items) == module.build_control_rows(list(items))
    for condition in ("wrong_same_act_number", "wrong_act_provision"):
        chosen = {}
        for row in substituted_rows(condition):
            key = row["substituted_evidence_key"]
            assert chosen.setdefault(row["evidence_key"], key) == key


def committed_audit():
    with audit_module.AUDIT_PATH.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def test_committed_negation_audit_matches_a_fresh_scan():
    flagged, _ = audit_module.audit(fixture_items(), module)
    assert committed_audit() == flagged


def test_negation_audit_flags_c1_c2_pairs_and_every_derived_control_row():
    rows = [row for row in committed_audit() if row["decision"] == "flag"]
    items = {row["benchmark_id"]: row for row in fixture_items()}
    fixture = [row for row in rows if row["row_type"] == "fixture"]
    control = [row for row in rows if row["row_type"] == "identity_control"]
    by_condition = {
        condition: {row["evidence_key"] for row in fixture if row["condition"] == condition}
        for condition in ("C1_negated_bare", "C2_negated_attributed")}
    assert by_condition["C1_negated_bare"] == by_condition["C2_negated_attributed"]
    assert len(fixture) == 22
    assert all(row["text"] == items[row["row_id"]]["hypothesis"] for row in fixture)
    assert all(row["expected_label"] == "CONTRADICTED" and row["reason"] for row in rows)
    c2_ids = {row["row_id"] for row in fixture if row["condition"] == "C2_negated_attributed"}
    expected = {(row["benchmark_id"], row["condition"])
                for row in module.build_control_rows(fixture_items())
                if row["benchmark_id"] in c2_ids}
    assert {(row["benchmark_id"], row["condition"]) for row in control} == expected
    assert len(control) == len(expected) == 44


def test_report_gives_primary_and_flagged_excluded_summaries():
    rows = module.build_control_rows(fixture_items())
    for row in rows:
        row["predicted_label"] = row["expected_label"]
        row["correct"] = True
    flagged = module.load_flagged_ids(audit_module.AUDIT_PATH)
    both = module.summarize_both(rows, flagged)
    primary = both["conditions"]
    sensitivity = both["sensitivity_excluding_negation_flagged"]
    for condition in primary:
        dropped = 11 if primary[condition]["n"] == 151 else 0
        assert sensitivity[condition]["n"] == primary[condition]["n"] - dropped


def test_final_negation_decisions_and_exclusion_set():
    rows = committed_audit()
    by_decision = {decision: [row for row in rows if row["decision"] == decision]
                   for decision in ("flag", "not_flag")}
    assert (len(by_decision["flag"]), len(by_decision["not_flag"])) == (66, 54)
    assert len(rows) == 120
    flag_keys = {row["evidence_key"] for row in by_decision["flag"]}
    left_in = {row["evidence_key"] for row in by_decision["not_flag"]}
    assert left_in == set(audit_module.REVIEWED_NOT_FLAGGED)
    assert not flag_keys & left_in
    assert module.load_flagged_ids(audit_module.AUDIT_PATH) == {
        row["benchmark_id"] for row in by_decision["flag"]}
    universal = re.compile(r"(?:^|\. )(?:Every|All|Each|Any)\b[^.]*\b(?:shall|may|is) not\b")
    for item in fixture_items():
        if item["condition"] == "C1_negated_bare" and universal.search(item["hypothesis"]):
            assert item["evidence_key"] in flag_keys | left_in


ROBERTA_ID = "FacebookAI/roberta-large-mnli"
ROBERTA_REVISION = "2a8f12d27941090092df78e4ba6f0928eb5eac98"
DEBERTA_ORDER = {0: "entailment", 1: "neutral", 2: "contradiction"}
ROBERTA_ORDER = {0: "contradiction", 1: "neutral", 2: "entailment"}


@pytest.mark.parametrize("model_id, revision, expected", [
    (module.MODEL_ID, module.MODEL_REVISION, DEBERTA_ORDER),
    (ROBERTA_ID, ROBERTA_REVISION, ROBERTA_ORDER),
])
def test_label_order_is_read_from_each_pinned_config(model_id, revision, expected):
    from transformers import AutoConfig
    config = AutoConfig.from_pretrained(model_id, revision=revision)
    assert config._commit_hash == revision
    assert module.label_order(config.id2label) == expected


def test_label_order_refuses_unknown_labels():
    with pytest.raises(ValueError, match="label map"):
        module.label_order({0: "LABEL_0", 1: "LABEL_1", 2: "LABEL_2"})


def fake_transformers(monkeypatch, id2label, commit="a" * 40, tokenizer="a" * 40):
    """Stand-in checkpoint whose output index 2 always wins."""
    import torch
    import transformers

    class FakeModel:
        config = SimpleNamespace(id2label=id2label, _commit_hash=commit)

        def to(self, device):
            return self

        def eval(self):
            return self

        def __call__(self, input_ids):
            return SimpleNamespace(
                logits=torch.tensor([[0.0, 0.0, 9.0]]).repeat(len(input_ids), 1))

    def fake_tokenizer(premises, hypotheses, **kwargs):
        return {"input_ids": torch.ones((len(premises), 4), dtype=torch.long)}

    monkeypatch.setattr(transformers.AutoTokenizer, "from_pretrained",
                        lambda *args, **kwargs: fake_tokenizer)
    monkeypatch.setattr(transformers.AutoModelForSequenceClassification, "from_pretrained",
                        lambda *args, **kwargs: FakeModel())
    monkeypatch.setattr(module, "tokenizer_commit", lambda *args: tokenizer)


def score_one():
    rows = module.build_control_rows([item()])[:1]
    return module.score_rows(rows, "fake/model", "a" * 40, 0.7, 512, "cpu", 8)[0]


@pytest.mark.parametrize("order, verdict", [
    (DEBERTA_ORDER, "CONTRADICTED"),
    ({0: "CONTRADICTION", 1: "NEUTRAL", 2: "ENTAILMENT"}, "ENTAILED"),
])
def test_verdict_follows_the_config_label_order(monkeypatch, order, verdict):
    fake_transformers(monkeypatch, order)
    assert score_one()["predicted_label"] == verdict


@pytest.mark.parametrize("wrong", [{"commit": "b" * 40}, {"commit": None},
                                   {"tokenizer": "b" * 40}])
def test_run_fails_when_resolved_revision_differs_from_pin(monkeypatch, wrong):
    fake_transformers(monkeypatch, ROBERTA_ORDER, **wrong)
    with pytest.raises(RuntimeError, match="resolved to revision"):
        score_one()


def test_default_model_keeps_deberta_pin_and_other_models_must_be_pinned():
    assert module.resolve_pin(module.MODEL_ID, None) == module.MODEL_REVISION
    assert module.resolve_pin(ROBERTA_ID, ROBERTA_REVISION) == ROBERTA_REVISION
    with pytest.raises(ValueError, match="required"):
        module.resolve_pin(ROBERTA_ID, None)
    with pytest.raises(ValueError, match="full commit SHA"):
        module.resolve_pin(ROBERTA_ID, "main")


def test_constructed_rows_equal_the_968_frozen_rows():
    path = ROOT / "outputs" / "identity_controls_construction.csv"
    with path.open(encoding="utf-8", newline="") as handle:
        frozen = list(csv.DictReader(handle))
    built = [{key: "" if value is None else str(value) for key, value in row.items()}
             for row in module.build_control_rows(fixture_items())]
    assert len(frozen) == 968
    assert built == frozen
