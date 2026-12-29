# HalfTruth

[![CI](https://github.com/sharifkhan96/HalfTruth/actions/workflows/ci.yml/badge.svg)](https://github.com/sharifkhan96/HalfTruth/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.9%2B-blue.svg)](https://www.python.org/)

**Catch agents who never lie but leave things out, and know when you have heard enough.**

An agent can mislead you using only true statements. HalfTruth models a judge facing
self-interested witnesses. It finds the smallest omission that flips a ruling, questions the
witnesses, and stops when it can prove that nothing still hidden would change the answer.

```
The lighthouse lamp
  After debate alone: accept (not proven)

  2. To Lamp supplier, anything against: "In March the harbour authority cut the
     promised range to 12 miles."
     That March notice was withdrawn in June.  [reject]
  ...
  Proven: reject, after 6 questions.
```

The supplier knew about June all along. The other witness could not object, because they
did not know there was anything to object to.

## What the study found

From simulations on random argument graphs ([method and full tables](docs/STUDY.md)):

- **Hiding one argument was enough to flip the ruling in 60% of cases.**
- **Debate alone is only as good as shared knowledge.** Two opposed witnesses with no
  knowledge in common left the judge wrong 29% of the time. With everything shared: 0%.
- **The first questions can make the judge worse.** If witnesses may not reply to a new
  answer, accuracy fell from 83% to 75% after one question. If they may reply, it rose to 88%.
- **Following the proof saves questions.** With 32 arguments it took 11 questions on average,
  against 33 for asking about the nearest arguments first and 48 for asking at random.
- **Lies break the guarantee.** With one lying witness and no shared knowledge, 26% of
  "proven" rulings were wrong.

## Try it

No dependencies beyond Python 3.9.

```bash
./demo.sh            # then open report.html
```

The page lets you play both sides: question the witnesses as the judge, or hide facts as the
spin doctor. On your own case:

```bash
pip install -e .
halftruth spin mycase.json       # the smallest omission that flips the ruling
halftruth examine mycase.json    # question the witnesses until it is proven
halftruth report mycase.json --html report.html
```

A case is a JSON file with a claim, arguments, who attacks what, and what each witness knows
and wants. Copy one from `cases/`.

## What it cannot do

- **It does not read text.** You write down the arguments and attacks yourself.
- **It assumes no false denials.** "Proven" means proven if the witnesses answered truthfully.
- **It has not been tested on people or language models.** The study uses simulated agents
  and random graphs.

## Layout

```
halftruth/  logic.py     rulings and proofs, one fixpoint used three ways
            spin.py      the misleading side: smallest omission, debate
            question.py  what to ask, how witnesses answer, when to stop
            worlds.py    random cases;  case.py, cli.py, report.py
cases/      six invented cases with answers worked out by hand
study/      the experiments and raw results
docs/       DESIGN.md (model, proofs, related work), STUDY.md
```

Run the tests with `pip install -e ".[test]" && pytest`. They check the guarantees by brute
force.

## License

MIT
