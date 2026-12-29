# HalfTruth design

For readers who know basic logic and Python. No background in argumentation is needed.

## The question

A judge must accept or reject a claim. Witnesses know facts the judge does not, and each
wants a particular ruling. They never say anything false, but they choose what to mention.

1. How much must a witness hide to flip the ruling?
2. What should the judge ask, and when is it safe to stop?

## The model

- **Arguments** attack other arguments. The judge can read an argument once it is on the
  table, and can see what it attacks.
- **The ruling** uses Dung's grounded semantics: an argument stands if everything attacking
  it is defeated by arguments that stand. The claim is accepted only if it stands. A standoff
  counts as a rejection, because the claim was not established.
- **The truth** is the ruling with every witness's knowledge on the table.
- **Debate**: witnesses take turns, and speak only if it gets them the ruling they want. They
  try adding one argument, then two, then everything they know.
- **The only question** is: *do you know anything against X that is not on the table?* A
  witness who does must name one such argument, but picks the one that harms them least.

## Knowing when to stop

Call an argument **closed** when every witness has said they know nothing more against it.
Denials stay true for the whole hearing, because knowledge does not change. Two sets bracket
the truth (`logic.py`):

- **Surely in**: only closed arguments may stand. This is the worst case for every argument.
- **Possibly in**: only closed arguments can defeat others. This is the best case.

If the claim is surely in, acceptance is proven. If it is not even possibly in, rejection is.

**Soundness.** *If all denials are true, a proven ruling equals the truth.*
Hidden arguments can attack only open ones. So a closed argument has all its attackers on
the table, and by induction on the fixpoint everything surely in stands in the full picture.
In the other direction, take any argument on the table that stands in the full picture. Each
of its closed attackers is defeated by some standing argument. A closed argument has no
hidden attackers, so that defender is on the table too, and by the same induction the
argument is possibly in.

**Acceptance cannot be proven sooner.** *If the claim is not surely in, some hidden arguments
consistent with every denial would stop it standing.* Give each open argument one hidden
attacker that also attacks itself. Then exactly the surely-in arguments stand.

**Rejection may be proven later than necessary.** "Possibly in" lets an open argument stand
in one place and be defeated in another. That can only delay a proof, never make it wrong.

**Termination.** Each question either puts an argument on the table or closes one for one
witness. With *n* arguments and *w* witnesses, a hearing takes at most *n·w + n* questions.
Once everything is closed the two sets are equal, so the hearing ends with the truth.

Each statement except the delay remark is tested by brute force or on random hearings in
`tests/test_theorems.py`.

## Choosing the question

| Policy | Asks about |
|---|---|
| `random` | anything still open |
| `breadth` | the open argument nearest the claim |
| `proof` | only arguments needed to prove the *current* ruling, using the fewest denials |
| `suspicious` | the same, but first asks a witness who *likes* the current ruling |

The idea behind `suspicious`: a witness who likes the ruling has had no reason to speak up. It
assumes the judge knows what each witness wants.

If an answer changes the ruling, the plan is rebuilt around the new one.

## What is new here, and what is not

| Earlier work | What it covers | Difference |
|---|---|---|
| Rahwan and Larson, argumentation mechanism design; with Tohmé, IJCAI 2009 | When agents gain by hiding arguments under grounded semantics | Agents reveal once. Here a judge can question them |
| Odekerken and others, stability and relevance (*Argument & Computation*, 2023) | When more information cannot change a result, and what is worth asking | The possible unknown arguments are listed in advance. Here they are not, and those answering have interests |
| Milgrom, 1981; Milgrom and Roberts, 1986 | Persuasion with checkable facts | No argument structure |
| Irving, Christiano and Amodei, *AI safety via debate*, 2018 | Opposing agents help a weaker judge | Here debate is the baseline, and questions cover what the opponent does not know |

The combination studied here is self-interested witnesses, unlisted unknowns, and a stopping
proof. A short literature search in December 2026 found no earlier work on it. That was
not a systematic review, so treat novelty as likely, not established.

## Limits

- Witnesses look one or two arguments ahead. They do not plan around future questions.
- Every argument is certain and every attack succeeds. There are no strengths or
  probabilities.
- Finding the smallest omission tries all subsets, so it suits about 20 arguments or fewer.
- The proof depends on truthful denials.
