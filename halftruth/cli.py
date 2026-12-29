"""Command line: spin, examine, report."""

import argparse
import json
import sys

from .case import CaseError, load
from .question import POLICIES, examine, verdict
from .spin import debate, ruling, smallest_omission, truth


def spin(args):
    case = load(args.case)
    hidden = smallest_omission(case)
    print(f"{case.title}\n  Claim: {case.texts[case.claim]}")
    print(f"  With everything on the table: {truth(case)}")
    if hidden is None:
        print("  No omission changes the ruling.")
        return 0
    flipped = ruling(case, case.everything & ~hidden)
    print(f"  Hide {bin(hidden).count('1')} and the ruling becomes {flipped}:")
    for name in case.names(hidden):
        print(f"    - {case.texts[case.ids.index(name)]}")
    return 0


def run_examine(args):
    case = load(args.case)
    start = debate(case)
    h = examine(case, args.policy, args.seed, rebut=not args.no_reply)
    if args.json:
        print(json.dumps({
            "after_debate": ruling(case, start), "verdict": verdict(h),
            "table": case.names(h.table), "sealed": case.names(h.closed),
            "questions": [{"about": case.ids[s.about], "witness": case.witnesses[s.witness].name,
                           "answer": None if s.answer is None else case.ids[s.answer],
                           "ruling": s.ruling} for s in h.steps]}, indent=2))
        return 0
    print(f"{case.title}\n  Claim: {case.texts[case.claim]}")
    print(f"  After debate alone: {ruling(case, start)} (not proven)\n")
    for n, s in enumerate(h.steps, 1):
        said = "Nothing more." if s.answer is None else case.texts[s.answer]
        print(f"  {n}. To {case.witnesses[s.witness].name}, anything against:"
              f" \"{case.texts[s.about]}\"\n     {said}  [{s.ruling}]")
    print(f"\n  Proven: {verdict(h)}, after {len(h.steps)} questions."
          "\n  If the witnesses answered truthfully, nothing still hidden can change this.")
    return 0


def run_report(args):
    from .report import render
    summary = None
    if args.study:
        with open(args.study, encoding="utf-8") as f:
            summary = json.load(f)
    with open(args.html, "w", encoding="utf-8") as f:
        f.write(render([load(p) for p in args.cases], summary))
    print(f"wrote {args.html}")
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(prog="halftruth", description=__doc__)
    sub = ap.add_subparsers(dest="command", required=True)
    p = sub.add_parser("spin", help="find the smallest omission that flips the ruling")
    p.add_argument("case")
    p.set_defaults(run=spin)
    p = sub.add_parser("examine", help="question the witnesses until the ruling is proven")
    p.add_argument("case")
    p.add_argument("--policy", choices=POLICIES, default="suspicious")
    p.add_argument("--seed", type=int, default=0)
    p.add_argument("--no-reply", action="store_true",
                   help="witnesses may not volunteer arguments between questions")
    p.add_argument("--json", action="store_true")
    p.set_defaults(run=run_examine)
    p = sub.add_parser("report", help="write an interactive HTML page")
    p.add_argument("cases", nargs="+")
    p.add_argument("--html", default="report.html")
    p.add_argument("--study", help="study/results/summary.json, to include the findings")
    p.set_defaults(run=run_report)
    args = ap.parse_args(argv)
    try:
        return args.run(args)
    except (CaseError, OSError) as e:
        print(f"halftruth: {e}", file=sys.stderr)
        return 2
