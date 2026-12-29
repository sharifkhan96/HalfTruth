"""Cross-examination: which question to ask, how witnesses answer, when to stop.

The only question is: "Do you know anything against X that is not on the table yet?"
A witness who knows something must name one such argument, but may choose which.
"""

import random
from dataclasses import dataclass, field

from .case import ACCEPT, REJECT
from .logic import IN, OUT, accepted, bits, label, proven
from .spin import debate, ruling

INF = float("inf")
POLICIES = ("random", "breadth", "proof", "suspicious")


@dataclass
class Step:
    about: int
    witness: int
    answer: object       # the argument named, or None
    ruling: str          # the ruling after the answer
    proven: object


@dataclass
class Hearing:
    case: object
    table: int
    denied: list = field(default_factory=list)   # per witness: arguments they closed
    steps: list = field(default_factory=list)

    def __post_init__(self):
        self.denied = self.denied or [0] * len(self.case.witnesses)

    @property
    def closed(self):
        mask = self.table
        for d in self.denied:
            mask &= d
        return mask

    @property
    def proven(self):
        return proven(self.case.att, self.table, self.closed, self.case.claim)

    def open_questions(self, among=None):
        among = self.table if among is None else among
        return [(x, i) for x in bits(among) for i, d in enumerate(self.denied)
                if not d >> x & 1]

    def ask(self, x, i, liar=False, rebut=False):
        named = answer(self.case, self.case.witnesses[i], self.table, x, liar)
        if named is None:
            self.denied[i] |= 1 << x
        else:
            self.table |= 1 << named
            if rebut:
                self.table = debate(self.case, self.table)
        self.steps.append(Step(x, i, named, ruling(self.case, self.table), self.proven))
        return named


def answer(case, witness, table, x, liar=False):
    """Truthful but self-serving: name the attacker that does the witness least harm.

    A liar also denies knowing anything when every honest answer would lose the ruling.
    """
    options = list(bits(case.att[x] & witness.knows & ~table))
    if not options:
        return None
    good = [o for o in options if ruling(case, table | 1 << o) == witness.goal]
    if good:
        return good[0]
    if liar and ruling(case, table) == witness.goal:
        return None
    return options[0]


# --- choosing the question -----------------------------------------------------------

def proof_costs(att, table, remaining):
    """Rank arguments by the denials needed to prove them accepted (fewest first).

    Every step costs a little even when nothing is left to ask. Without that, two closed
    arguments in a loop could each be listed as the reason for the other.
    """
    cost = {x: INF for x in bits(table)}
    changed = True
    while changed:
        changed = False
        for x in cost:
            total = remaining[x] * 1000 + 1
            for y in bits(att[x] & table):
                total += min((cost[z] for z in bits(att[y] & table)), default=INF)
            if total < cost[x]:
                cost[x] = total
                changed = True
    return cost


def proof_arguments(case, table, remaining):
    """Arguments that must be closed to prove the ruling that currently holds."""
    att, claim = case.att, case.claim
    state = label(att, table, claim)
    needed = 0
    if state in (IN, OUT):
        cost = proof_costs(att, table, remaining)
        root = claim if state == IN else min(bits(att[claim] & table), key=cost.get)
        todo = [root]
        while todo:
            x = todo.pop()
            if needed >> x & 1:
                continue
            needed |= 1 << x
            for y in bits(att[x] & table):
                todo.append(min(bits(att[y] & table), key=cost.get))
        return needed
    # A standoff: keep, for each argument that must not win, one attacker still standing.
    inside = accepted(att, table)
    blocked, todo = 0, [claim]
    while todo:
        z = todo.pop()
        if blocked >> z & 1:
            continue
        blocked |= 1 << z
        standing = [y for y in bits(att[z] & table) if not att[y] & inside]
        y = min(standing, key=lambda a: (not needed >> a & 1, remaining[a], a))
        needed |= 1 << y
        todo.extend(bits(att[y] & table))
    return needed


def depths(case, table):
    depth, frontier = {case.claim: 0}, [case.claim]
    while frontier:
        nxt = []
        for x in frontier:
            for y in bits(case.att[x] & table):
                if y not in depth:
                    depth[y] = depth[x] + 1
                    nxt.append(y)
        frontier = nxt
    return depth


def choose(hearing, policy, rng):
    case, table = hearing.case, hearing.table
    if policy == "random":
        return rng.choice(hearing.open_questions())
    depth = depths(case, table)
    if policy == "breadth":
        pool = hearing.open_questions()
        nearest = min(depth.get(x, INF) for x, _ in pool)
        return rng.choice([q for q in pool if depth.get(q[0], INF) == nearest])
    remaining = [sum(not d >> x & 1 for d in hearing.denied) for x in range(len(case.att))]
    pool = hearing.open_questions(proof_arguments(case, table, remaining))
    if policy == "suspicious":
        # Whoever likes the ruling has had no reason to speak up. Ask them first.
        now = ruling(case, table)
        happy = [q for q in pool if case.witnesses[q[1]].goal == now]
        pool = happy or pool
    nearest = min(depth.get(x, INF) for x, _ in pool)
    return rng.choice([q for q in pool if depth.get(q[0], INF) == nearest])


def examine(case, policy="suspicious", seed=0, start=None, liars=(), budget=None,
            rebut=True):
    """Debate first, then ask questions until the ruling is proven.

    With `rebut`, witnesses may volunteer more arguments after every answer. The study
    shows why this is the default: without it, the first questions do harm.
    """
    if policy not in POLICIES:
        raise ValueError(f"unknown policy {policy!r}")
    rng = random.Random(seed)
    hearing = Hearing(case, debate(case) if start is None else start)
    while hearing.proven is None and (budget is None or len(hearing.steps) < budget):
        x, i = choose(hearing, policy, rng)
        hearing.ask(x, i, liar=i in liars, rebut=rebut)
    return hearing


def verdict(hearing):
    p = hearing.proven
    return None if p is None else (ACCEPT if p else REJECT)
