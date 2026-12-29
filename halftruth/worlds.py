"""Random cases for the study."""

from .case import ACCEPT, REJECT, Case, Witness
from .spin import truth

SHAPES = ("tree", "web", "loops")


def graph(rng, n, shape):
    """Every argument attacks an earlier one, so all of them bear on the claim.

    tree   nothing else
    web    a third as many extra attacks, still without cycles
    loops  as web, and a fifth of the attacks on arguments other than the claim are mutual
    """
    att = [0] * n
    for x in range(1, n):
        att[rng.randrange(x)] |= 1 << x
    if shape != "tree":
        for _ in range(n // 3):
            a, b = sorted(rng.sample(range(n), 2))
            att[a] |= 1 << b
    if shape == "loops":
        for a in range(1, n):
            for b in range(a + 1, n):
                if att[a] >> b & 1 and rng.random() < 0.2:
                    att[b] |= 1 << a
    return att


def world(rng, n, shape, sharing, goals=(ACCEPT, REJECT)):
    """Each argument has one owner; every other witness also knows it with P = sharing."""
    att = graph(rng, n, shape)
    knows = [1] * len(goals)
    for x in range(1, n):
        owner = rng.randrange(len(goals))
        for i in range(len(goals)):
            if i == owner or rng.random() < sharing:
                knows[i] |= 1 << x
    names = [f"W{i + 1}" for i in range(len(goals))]
    return Case(att, [Witness(*w) for w in zip(names, goals, knows)],
                ids=[f"a{x}" for x in range(n)], texts=[""] * n)


def balanced(rng, n, shape, sharing, count, goals=(ACCEPT, REJECT)):
    """Half the claims are truly acceptable. Unbalanced samples would favour "reject"."""
    left = {ACCEPT: count - count // 2, REJECT: count // 2}
    out = []
    while len(out) < count:
        case = world(rng, n, shape, sharing, goals)
        t = truth(case)
        if left[t]:
            left[t] -= 1
            out.append((case, t))
    return out
