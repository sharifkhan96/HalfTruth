import json
import random
import shutil
import subprocess
from pathlib import Path

import pytest

from halftruth.case import load
from halftruth.question import Hearing
from halftruth.report import render
from halftruth.spin import debate
from halftruth.worlds import SHAPES, world

ROOT = Path(__file__).resolve().parent.parent

CHECK = """
const R = require(process.argv[1]);
const jobs = JSON.parse(require('fs').readFileSync(0));
for (const {c, start, steps} of jobs) {
  let table = R.debate(c), denied = c.witnesses.map(() => 0);
  if (table !== start) throw Error('debate differs');
  for (const [x, i, named, after, proof] of steps) {
    const a = R.answer(c, c.witnesses[i], table, x);
    if (a !== named) throw Error('answer differs');
    if (a === null) denied[i] |= 1 << x; else table = R.debate(c, table | 1 << a);
    if (table !== after) throw Error('table differs');
    const closed = denied.reduce((m, d) => m & d, table);
    if (R.proven(c.att, table, closed, c.claim) !== proof) throw Error('proof differs');
  }
}
console.log(jobs.length);
"""


@pytest.mark.skipif(not shutil.which("node"), reason="needs Node.js")
def test_the_page_and_the_library_agree():
    rng, jobs = random.Random(9), []
    for _ in range(300):
        case = world(rng, rng.randint(2, 12), rng.choice(SHAPES), rng.random())
        h, steps = Hearing(case, debate(case)), []
        start = h.table
        while h.open_questions():
            x, i = rng.choice(h.open_questions())
            named = h.ask(x, i, rebut=True)
            steps.append([x, i, named, h.table, h.proven])
        jobs.append({"start": start, "steps": steps, "c": {
            "att": case.att, "claim": case.claim,
            "witnesses": [{"goal": w.goal, "knows": w.knows} for w in case.witnesses]}})
    run = subprocess.run(["node", "-e", CHECK, str(ROOT / "halftruth" / "rules.js")],
                         input=json.dumps(jobs), capture_output=True, text=True)
    assert run.returncode == 0, run.stderr
    assert run.stdout.strip() == "300"


def test_page_is_complete_and_escapes_text():
    case = load(ROOT / "cases" / "01_one_omission.json")
    case.texts[0] = "</script><b>x"
    page = render([case])
    assert "</script><b>x" not in page
    assert "/*DATA*/" not in page and "/*RULES*/" not in page
