# Study: misleading by omission, and how questions undo it

## Questions

- **RQ1.** How much must be hidden to flip a ruling?
- **RQ2.** Does debate between opposed witnesses protect the judge?
- **RQ3.** Which questioning policy proves the ruling with the fewest questions?
- **RQ4.** What if the judge stops early?
- **RQ5.** What if witnesses lie?

## Method

**Cases.** Random graphs in which every argument bears on the claim, in three shapes: trees,
webs (extra attacks) and loops (some mutual attacks). In every setting half the claims are
truly acceptable, so guessing scores 50%.

**Knowledge.** Each argument has one owner. The other witness also knows it with a set
probability, called *sharing*.

**Size.** 400 cases per setting. All policies see the same cases. Intervals are 95%: Wilson for
rates, normal approximation for means.

## Results

### RQ1: one hidden argument is usually enough

Smallest omission that flips the ruling, 1,200 cases per row:

| Arguments | 1 | 2 | 3 | 4 or more |
|---:|---:|---:|---:|---:|
| 8 | 59% | 26% | 10% | 4% |
| 12 | 63% | 22% | 11% | 5% |
| 16 | 58% | 24% | 12% | 8% |

The number needed barely grew with the size of the case.

### RQ2: debate protects only what is shared

Wrong rulings after debate, 16 arguments, 1,200 cases per column:

| Sharing | 0% | 25% | 50% | 75% | 100% |
|---|---:|---:|---:|---:|---:|
| Wrong | 28.9% | 22.3% | 20.3% | 9.9% | 0% |

The zero is guaranteed: a witness who wants the true ruling and knows everything can always
reveal everything. When both witnesses wanted acceptance, neither had a reason to speak and
the judge accepted every claim.

### RQ3: follow the proof

Average questions until proven, no replies between questions, 6,000 cases per row:

| Arguments | Random | Breadth | Proof | Suspicious |
|---:|---:|---:|---:|---:|
| 8 | 13.4 | 12.6 | 6.0 | 5.9 |
| 16 | 25.7 | 20.6 | 8.4 | 8.3 |
| 24 | 37.2 | 27.7 | 10.1 | 10.2 |
| 32 | 47.7 | 33.0 | 11.2 | 11.2 |

At 32 arguments, following the proof saved 21.9 questions per case against breadth (interval
21.5 to 22.3). All 144,000 truthful hearings in RQ3 and RQ4 ended with the true ruling, as the
soundness result says they must.

### RQ4: stopping early is dangerous unless witnesses can reply

Correct rulings after *k* questions, 16 arguments, 6,000 cases:

| Policy | Replies | 0 | 1 | 2 | 5 | 10 |
|---|---|---:|---:|---:|---:|---:|
| Proof | no | 83.4% | 79.4% | 80.7% | 86.5% | 92.6% |
| Suspicious | no | 83.4% | 74.9% | 83.6% | 88.0% | 92.7% |
| Proof | yes | 83.4% | 85.9% | 89.0% | 94.5% | 97.8% |
| Suspicious | yes | 83.4% | 87.9% | 91.5% | 96.6% | 99.5% |

Without replies, the first question *lowered* accuracy under all four policies. The likely
reason is that debate ends in a balance: each side has said what it needs to. A question pulls
out one more argument, and the witness who could rebut it gets no turn. With replies, the dip
is gone for all four policies, apart from a 0.1-point wobble under breadth.

This was not predicted. The dip appeared in the RQ3 data, and the version with replies was
added to test the explanation.

Suspicion paid off mainly with replies. It saved 0.40 questions per case (interval 0.37 to
0.43) and was more accurate at every early stop shown. Without replies it saved only 0.10
(0.05 to 0.16), and its first question did the most harm.

### RQ5: lies break the guarantee, shared knowledge restores it

Here a liar denies knowing anything when every honest answer would lose them the ruling. The
table shows wrong "proven" rulings, 16 arguments, `proof` policy, no replies:

| Sharing | 0% | 25% | 50% | 75% | 100% |
|---|---:|---:|---:|---:|---:|
| One liar | 25.6% | 19.5% | 14.7% | 6.7% | 0% |
| Both lie | 30.3% | 23.8% | 19.2% | 11.5% | 0% |

With no shared knowledge, two liars leave the judge about as badly off as debate alone.

## Threats to validity

- **Random graphs are not real debates.** The percentages describe these graphs. The
  direction of the effects is more likely to carry over than their size.
- **Simple witnesses.** They look one or two arguments ahead. A witness who planned around
  the questions could hide things better, or use the replies to mislead.
- **Known interests.** The suspicious policy is told what each witness wants.
- **One question type.** Other questions might need fewer turns.
- **Explored, not preregistered.** RQ4 came out of the data and should be repeated in another
  setting.

## Next steps

1. Repeat RQ4 with language-model witnesses who hold private facts.
2. Let the judge spend questions checking denials, and measure what a lie then costs.
3. Give witnesses deeper planning and see whether the benefit of replies survives.
4. Use argument graphs taken from real debates.

## Reproduce it

```bash
python3 study/run.py                  # about 70 seconds on 8 cores
python3 study/run.py --only rebut     # one experiment, about 20 seconds
```

Seeds are fixed. Raw results are in `study/results/`.
