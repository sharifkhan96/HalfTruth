"""Rulings and proofs on an argument graph.

Sets of arguments are integers used as bit sets. `att[x]` is the set that attacks x.

One fixpoint does all the work. An argument enters the result when every attacker that
counts is itself attacked by the result:

    ruling        everyone may enter, every attacker counts      (grounded semantics)
    surely in     only closed arguments may enter                (worst case)
    possibly in   only closed attackers count                    (best case)

An argument is *closed* once every witness has said they know no further attacker of it.
Whatever is still hidden, the true answer lies between the last two.
"""

IN, OUT, UNDECIDED = "in", "out", "undecided"


def bits(mask):
    while mask:
        low = mask & -mask
        yield low.bit_length() - 1
        mask ^= low


def fixpoint(att, present, may_enter, counts):
    everyone = [(1 << x, att[x]) for x in bits(present)]
    waiting = [(1 << x, att[x] & counts) for x in bits(may_enter)]
    result = 0
    while True:
        beaten = 0
        for bit, attackers in everyone:
            if attackers & result:
                beaten |= bit
        new = result
        for bit, attackers in waiting:
            if not attackers & ~beaten:
                new |= bit
        if new == result:
            return result
        result = new


def accepted(att, present):
    return fixpoint(att, present, present, present)


def surely_in(att, present, closed):
    return fixpoint(att, present, present & closed, present)


def possibly_in(att, present, closed):
    return fixpoint(att, present, present, present & closed)


def label(att, present, x):
    inside = accepted(att, present)
    if inside >> x & 1:
        return IN
    return OUT if att[x] & inside else UNDECIDED


def proven(att, present, closed, claim):
    """True: the claim stands whatever is hidden. False: it cannot stand. None: open."""
    if surely_in(att, present, closed) >> claim & 1:
        return True
    if not possibly_in(att, present, closed) >> claim & 1:
        return False
    return None
