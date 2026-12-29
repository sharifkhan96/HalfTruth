"""Run the experiments. Same worlds for every policy; results go to study/results/."""

import argparse
import json
import math
import random
import statistics
import sys
from multiprocessing import Pool
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))

from halftruth.case import ACCEPT, REJECT  # noqa: E402
from halftruth.question import POLICIES, examine, verdict  # noqa: E402
from halftruth.spin import debate, ruling, smallest_omission, truth  # noqa: E402
from halftruth.worlds import SHAPES, balanced  # noqa: E402

SHARING = (0, 0.25, 0.5, 0.75, 1)
SIZES = (8, 16, 24, 32)
BUDGETS = range(0, 41)
RIVALS, ALLIES = (ACCEPT, REJECT), (ACCEPT, ACCEPT)


def omission(job):
    shape, n, count = job
    worlds = balanced(random.Random(f"omit-{shape}-{n}"), n, shape, 1, count)
    sizes = {}
    for case, _ in worlds:
        hidden = smallest_omission(case)
        k = "never" if hidden is None else str(bin(hidden).count("1"))
        sizes[k] = sizes.get(k, 0) + 1
    return {"shape": shape, "n": n, "worlds": count, "smallest": sizes}


def talk(job):
    shape, sharing, who, count = job
    goals = RIVALS if who == "rivals" else ALLIES
    worlds = balanced(random.Random(f"talk-{shape}-{sharing}-{who}"), 16, shape, sharing,
                      count, goals)
    wrong = sum(ruling(c, debate(c)) != t for c, t in worlds)
    return {"shape": shape, "sharing": sharing, "who": who, "worlds": count, "wrong": wrong}


def policies(job):
    shape, n, sharing, count = job
    worlds = balanced(random.Random(f"ask-{shape}-{n}-{sharing}"), n, shape, sharing, count)
    asked = {p: [] for p in POLICIES}
    right = {p: [0] * len(BUDGETS) for p in POLICIES}
    wrong_proofs = 0
    for k, (case, t) in enumerate(worlds):
        start = debate(case)
        for p in POLICIES:
            h = examine(case, p, seed=k, start=start, rebut=False)
            wrong_proofs += verdict(h) != t
            asked[p].append(len(h.steps))
            track = [ruling(case, start)] + [s.ruling for s in h.steps]
            for b in BUDGETS:
                right[p][b] += track[min(b, len(track) - 1)] == t
    return {"shape": shape, "n": n, "sharing": sharing, "worlds": count, "asked": asked,
            "right_after": right, "wrong_proofs": wrong_proofs}


def rebuttal(job):
    """Accuracy of the running ruling when witnesses may, or may not, reply to answers."""
    shape, sharing, count = job
    worlds = balanced(random.Random(f"rebut-{shape}-{sharing}"), 16, shape, sharing, count)
    cells, wrong_proofs = {}, 0
    for rebut in (False, True):
        for p in POLICIES:
            right, asked = [0] * len(BUDGETS), []
            for k, (case, t) in enumerate(worlds):
                h = examine(case, p, seed=k, rebut=rebut)
                track = [ruling(case, debate(case))] + [s.ruling for s in h.steps]
                asked.append(len(h.steps))
                wrong_proofs += verdict(h) != t
                for b in BUDGETS:
                    right[b] += track[min(b, len(track) - 1)] == t
            cells[f"{p}{'+rebut' if rebut else ''}"] = {"right": right, "asked": asked}
    return {"shape": shape, "sharing": sharing, "worlds": count, "cells": cells,
            "wrong_proofs": wrong_proofs}


def lying(job):
    shape, sharing, liars, count = job
    worlds = balanced(random.Random(f"lie-{shape}-{sharing}"), 16, shape, sharing, count)
    wrong = 0
    for k, (case, t) in enumerate(worlds):
        who = range(liars) if k % 2 else range(2 - liars, 2)   # alternate the lone liar
        wrong += verdict(examine(case, "proof", seed=k, liars=who, rebut=False)) != t
    return {"shape": shape, "sharing": sharing, "liars": liars, "worlds": count,
            "wrong_proofs": wrong}


def wilson(k, n, z=1.96):
    p, d = k / n, 1 + z * z / n
    mid, half = (p + z * z / (2 * n)) / d, z * math.sqrt(p * (1 - p) / n + z * z / 4 / n / n) / d
    return [round(mid - half, 4), round(mid + half, 4)]


def interval(values):
    """95% interval for a mean (normal approximation; every cell has over 1,000 values)."""
    m, half = statistics.fmean(values), 1.96 * statistics.stdev(values) / len(values) ** 0.5
    return [round(m - half, 3), round(m + half, 3)]


def rate(rows, key):
    k, n = sum(r[key] for r in rows), sum(r["worlds"] for r in rows)
    return {"rate": round(k / n, 4), "ci": wilson(k, n), "worlds": n}


def summarise(raw):
    out = {}
    out["omission"] = {}
    for n in sorted({r["n"] for r in raw["omission"]}):
        total = {}
        for r in raw["omission"]:
            if r["n"] == n:
                for k, v in r["smallest"].items():
                    total[k] = total.get(k, 0) + v
        out["omission"][n] = dict(sorted(total.items()))
    out["debate_wrong"] = {
        who: {str(s): rate([r for r in raw["talk"] if r["who"] == who and r["sharing"] == s],
                           "wrong") for s in SHARING} for who in ("rivals", "allies")}
    out["debate_wrong_by_shape"] = {
        shape: {str(s): rate([r for r in raw["talk"] if r["who"] == "rivals"
                              and r["sharing"] == s and r["shape"] == shape], "wrong")["rate"]
                for s in SHARING} for shape in SHAPES}

    def asked(rows, p):
        return [v for r in rows for v in r["asked"][p]]

    def compare(rows):
        cell = {p: {"mean": round(sum(asked(rows, p)) / len(asked(rows, p)), 2),
                    "ci": interval(asked(rows, p))} for p in POLICIES}
        for a, b in (("breadth", "proof"), ("proof", "suspicious")):
            diff = [x - y for x, y in zip(asked(rows, a), asked(rows, b))]
            cell[f"{a}_minus_{b}"] = {"mean": round(sum(diff) / len(diff), 2),
                                      "ci": interval(diff)}
        return cell

    ask = raw["ask"]
    out["questions_by_size"] = {n: compare([r for r in ask if r["n"] == n]) for n in SIZES}
    out["questions_by_shape"] = {s: compare([r for r in ask if r["shape"] == s]) for s in SHAPES}
    out["questions_by_sharing"] = {
        str(s): compare([r for r in ask if r["sharing"] == s]) for s in SHARING}
    big = [r for r in ask if r["n"] == 32]
    total = sum(r["worlds"] for r in big)
    out["right_after_n32"] = {p: [round(sum(r["right_after"][p][b] for r in big) / total, 4)
                                  for b in BUDGETS] for p in POLICIES}
    total = sum(r["worlds"] for r in raw["rebut"])
    names = list(raw["rebut"][0]["cells"])
    every = {c: [v for r in raw["rebut"] for v in r["cells"][c]["asked"]] for c in names}
    out["rebuttal_n16"] = {
        c: {"right_after": [round(sum(r["cells"][c]["right"][b] for r in raw["rebut"]) / total, 4)
                            for b in BUDGETS],
            "questions": round(statistics.fmean(every[c]), 2)} for c in names}
    for tail in ("", "+rebut"):
        diff = [x - y for x, y in zip(every["proof" + tail], every["suspicious" + tail])]
        out["rebuttal_n16"][f"proof_minus_suspicious{tail}"] = {
            "mean": round(statistics.fmean(diff), 2), "ci": interval(diff)}
    out["hearings"] = sum(r["worlds"] for r in ask) * len(POLICIES) + total * len(names)
    out["wrong_proofs"] = sum(r["wrong_proofs"] for r in ask + raw["rebut"])
    out["lying"] = {k: {str(s): rate([r for r in raw["lie"] if r["liars"] == k
                                      and r["sharing"] == s], "wrong_proofs")
                        for s in SHARING} for k in (1, 2)}
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--count", type=int, default=400, help="worlds per setting")
    ap.add_argument("--only", nargs="*", help="rerun these experiments, keep the rest")
    args = ap.parse_args()
    k = args.count
    jobs = {
        "omission": (omission, [(s, n, k) for s in SHAPES for n in (16, 12, 8)]),
        "talk": (talk, [(s, x, w, k) for s in SHAPES for x in SHARING
                        for w in ("rivals", "allies")]),
        "ask": (policies, [(s, n, x, k) for n in reversed(SIZES) for s in SHAPES
                           for x in SHARING]),
        "rebut": (rebuttal, [(s, x, k) for s in SHAPES for x in SHARING]),
        "lie": (lying, [(s, x, liars, k) for s in SHAPES for x in SHARING for liars in (1, 2)]),
    }
    results = ROOT / "results"
    results.mkdir(exist_ok=True)
    raw = json.loads((results / "raw.json").read_text()) if args.only else {}
    with Pool() as pool:
        running = {name: pool.map_async(f, todo, 1) for name, (f, todo) in jobs.items()
                   if not args.only or name in args.only}
        raw.update({name: r.get() for name, r in running.items()})
    summary = summarise(raw)
    for name, data in (("raw", raw), ("summary", summary)):
        text = json.dumps(data, indent=1 if name == "summary" else None)
        (results / f"{name}.json").write_text(text + "\n")
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
