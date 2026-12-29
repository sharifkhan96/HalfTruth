"""One self-contained HTML page: play the cases, then read what the study found."""

import json
from pathlib import Path

from .case import CaseError
from .question import examine
from .spin import smallest_omission, truth

HERE = Path(__file__).resolve().parent


def pack(case):
    if len(case.att) > 30:
        raise CaseError("the page supports at most 30 arguments per case")
    hidden = smallest_omission(case)
    h = examine(case)
    return {
        "title": case.title, "lesson": case.lesson, "texts": case.texts, "att": case.att,
        "claim": case.claim, "truth": truth(case),
        "witnesses": [{"name": w.name, "goal": w.goal, "knows": w.knows}
                      for w in case.witnesses],
        "omission": hidden, "method": [[s.about, s.witness] for s in h.steps]}


def findings(summary):
    r, w = summary["rebuttal_n16"], summary["debate_wrong"]["rivals"]
    big = summary["questions_by_size"]["32"]
    return {"reply": r["suspicious+rebut"]["right_after"][:21],
            "silent": r["suspicious"]["right_after"][:21],
            "sharing": [[k, v["rate"]] for k, v in w.items()],
            "lying": [[k, v["rate"]] for k, v in summary["lying"]["1"].items()],
            "questions": [[p, big[p]["mean"]] for p in ("random", "breadth", "proof")]}


def render(cases, summary=None):
    data = {"cases": [pack(c) for c in cases], "study": findings(summary) if summary else None}
    text = json.dumps(data, ensure_ascii=False).replace("<", "\\u003c")
    page = (HERE / "page.html").read_text(encoding="utf-8")
    rules = (HERE / "rules.js").read_text(encoding="utf-8")
    return page.replace("/*RULES*/", rules).replace("/*DATA*/", text)
