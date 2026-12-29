import json
from pathlib import Path

import pytest

from halftruth.case import CaseError, from_dict, load
from halftruth.cli import main
from halftruth.question import examine, verdict
from halftruth.spin import debate, ruling, smallest_omission, truth

CASES = Path(__file__).resolve().parent.parent / "cases"
EXPECTED = json.loads((CASES / "MANIFEST.json").read_text())


@pytest.mark.parametrize("name", EXPECTED)
def test_case_matches_the_answer_worked_out_by_hand(name):
    case, want = load(CASES / f"{name}.json"), EXPECTED[name]
    assert truth(case) == want["truth"]
    assert ruling(case, debate(case)) == want["after_debate"]
    assert bin(smallest_omission(case)).count("1") == want["smallest_omission"]
    assert verdict(examine(case)) == want["truth"]


def test_proof_leaves_the_irrelevant_arguments_alone():
    case = load(CASES / "03_noise.json")
    asked = {case.ids[s.about] for s in examine(case).steps}
    assert not asked & {"K", "V", "E", "Q"}


def test_a_lying_witness_can_break_the_proof():
    case = load(CASES / "01_one_omission.json")
    assert verdict(examine(case, liars=(0,))) == "accept" != truth(case)


def test_bad_cases_are_explained(tmp_path, capsys):
    data = json.loads((CASES / "01_one_omission.json").read_text())
    data["witnesses"][0]["knows"].remove("W")
    with pytest.raises(CaseError, match="no witness knows: W"):
        from_dict(data)
    bad = tmp_path / "bad.json"
    bad.write_text("{")
    assert main(["examine", str(bad)]) == 2
    assert "not valid JSON" in capsys.readouterr().err


def test_cli(capsys):
    assert main(["spin", str(CASES / "04_no_opponent.json")]) == 0
    assert "Hide 2" in capsys.readouterr().out
    assert main(["examine", str(CASES / "04_no_opponent.json"), "--json"]) == 0
    assert json.loads(capsys.readouterr().out)["verdict"] == "reject"
