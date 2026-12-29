"""The guarantees, checked by brute force on small random graphs."""

import random

import pytest

from halftruth.case import ACCEPT, REJECT
from halftruth.logic import accepted, bits, possibly_in, proven, surely_in
from halftruth.question import POLICIES, examine, verdict
from halftruth.spin import debate, ruling, smallest_omission, truth
from halftruth.worlds import SHAPES, world


def random_graph(rng, n, p):
    return [sum(1 << b for b in range(n) if rng.random() < p) for _ in range(n)]


def grounded_by_definition(att, present):
    """Least set equal to the arguments it defends, found by trying every set."""
    members = list(bits(present))
    fixed = []
    for code in range(1 << len(members)):
        s = sum(1 << m for i, m in enumerate(members) if code >> i & 1)
        defended = 0
        for x in members:
            if all(att[y] & s for y in bits(att[x] & present)):
                defended |= 1 << x
        if defended == s:
            fixed.append(s)
    least = min(fixed, key=lambda s: bin(s).count("1"))
    assert all(least & s == least for s in fixed)
    return least


def test_ruling_is_grounded_semantics():
    rng = random.Random(1)
    for _ in range(300):
        n = rng.randint(1, 7)
        att = random_graph(rng, n, rng.choice((0.1, 0.25, 0.4)))
        present = rng.getrandbits(n) | 1
        assert accepted(att, present) == grounded_by_definition(att, present)


def test_nothing_hidden_can_overturn_a_proof():
    """Hide any arguments that respect the denials: the proven ruling must hold."""
    rng = random.Random(2)
    settled = 0
    for _ in range(6000):
        n, extra = rng.randint(2, 5), rng.randint(1, 4)
        att = random_graph(rng, n + extra, rng.choice((0.15, 0.3)))
        table = (1 << n) - 1
        closed = rng.getrandbits(n) | rng.getrandbits(n)
        for x in bits(closed):
            att[x] &= table                       # nobody hides an attacker of x
        p = proven(att, table, closed, 0)
        if p is not None:
            settled += 1
            assert bool(accepted(att, (1 << n + extra) - 1) & 1) == p
    assert settled > 1000


def test_an_unproven_acceptance_can_always_be_overturned():
    """Give each open argument a hidden attacker that attacks itself: the claim falls."""
    rng = random.Random(3)
    for _ in range(2000):
        n = rng.randint(1, 7)
        att = random_graph(rng, n, 0.2)
        table, closed = (1 << n) - 1, rng.getrandbits(n)
        spoiled = [a if closed >> x & 1 else a | 1 << n for x, a in enumerate(att)]
        spoiled.append(1 << n)
        inside = accepted(spoiled, (1 << n + 1) - 1)
        assert inside == surely_in(att, table, closed)


def test_everything_closed_means_no_doubt():
    rng = random.Random(4)
    for _ in range(500):
        n = rng.randint(1, 8)
        att = random_graph(rng, n, 0.25)
        full = (1 << n) - 1
        assert surely_in(att, full, full) == possibly_in(att, full, full) == accepted(att, full)


@pytest.mark.parametrize("policy", POLICIES)
@pytest.mark.parametrize("shape", SHAPES)
def test_every_hearing_ends_with_the_truth(policy, shape):
    rng = random.Random(5)
    goals = [(ACCEPT, REJECT), (ACCEPT, ACCEPT), (REJECT, REJECT, ACCEPT), (REJECT,)]
    for k in range(200):
        n = rng.randint(2, 14)
        case = world(rng, n, shape, rng.random(), rng.choice(goals))
        h = examine(case, policy, seed=k, rebut=bool(k % 2))
        assert verdict(h) == truth(case)
        assert len(h.steps) <= n * len(case.witnesses) + n


def test_an_informed_opponent_makes_debate_enough():
    rng = random.Random(6)
    for _ in range(300):
        case = world(rng, 10, rng.choice(SHAPES), 1)
        assert ruling(case, debate(case)) == truth(case)


def test_smallest_omission_is_smallest():
    rng = random.Random(7)
    for _ in range(60):
        case = world(rng, 7, "web", 1)
        hidden = smallest_omission(case)
        flips = [m for m in range(0, 1 << 7, 2)
                 if ruling(case, case.everything & ~m) != truth(case)]
        if hidden is None:
            assert not flips
        else:
            assert hidden in flips
            assert bin(hidden).count("1") == min(bin(m).count("1") for m in flips)
