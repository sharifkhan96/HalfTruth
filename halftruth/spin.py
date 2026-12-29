"""The other side of the table: mislead without saying anything false."""

from itertools import combinations

from .case import ACCEPT, REJECT
from .logic import accepted, bits


def ruling(case, present):
    return ACCEPT if accepted(case.att, present) >> case.claim & 1 else REJECT


def truth(case):
    return ruling(case, case.everything)


def smallest_omission(case, limit=None):
    """Fewest arguments to hide from the full picture so that the ruling flips.

    Exact: tries every set of size 1, then 2, and so on. Returns a bit set, or None.
    """
    honest = truth(case)
    others = [x for x in bits(case.everything) if x != case.claim]
    for size in range(1, (limit or len(others)) + 1):
        for hidden in combinations(others, size):
            mask = sum(1 << x for x in hidden)
            if ruling(case, case.everything & ~mask) != honest:
                return mask
    return None


def volunteer(case, witness, table):
    """The least this witness can add to get their ruling: 1 argument, 2, or everything."""
    private = [x for x in bits(witness.knows & ~table)]
    for size in (1, 2):
        for extra in combinations(private, size):
            mask = table | sum(1 << x for x in extra)
            if ruling(case, mask) == witness.goal:
                return mask
    mask = table | witness.knows
    return mask if ruling(case, mask) == witness.goal else table


def debate(case, table=0):
    """Witnesses speak only when it helps them, until nobody can improve their position."""
    table |= 1 << case.claim
    quiet = 0
    turn = 0
    while quiet < len(case.witnesses):
        w = case.witnesses[turn % len(case.witnesses)]
        turn += 1
        new = table if ruling(case, table) == w.goal else volunteer(case, w, table)
        quiet = quiet + 1 if new == table else 0
        table = new
    return table
