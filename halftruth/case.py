"""Cases: a claim, the arguments around it, and witnesses who each know some of them."""

import json
from dataclasses import dataclass, field

ACCEPT, REJECT = "accept", "reject"


@dataclass
class Witness:
    name: str
    goal: str          # the ruling this witness wants
    knows: int         # bit set of arguments


@dataclass
class Case:
    att: list          # att[x] = bit set of the arguments that attack x
    witnesses: list
    claim: int = 0
    ids: list = field(default_factory=list)
    texts: list = field(default_factory=list)
    title: str = ""
    lesson: str = ""

    @property
    def everything(self):
        return (1 << len(self.att)) - 1

    def names(self, mask):
        return [self.ids[x] for x in range(len(self.att)) if mask >> x & 1]


class CaseError(ValueError):
    pass


def from_dict(data):
    try:
        ids = list(data["arguments"])
        index = {name: i for i, name in enumerate(ids)}
        att = [0] * len(ids)
        for source, target in data["attacks"]:
            att[index[target]] |= 1 << index[source]
        claim = index[data["claim"]]
        witnesses = []
        for w in data["witnesses"]:
            if w["goal"] not in (ACCEPT, REJECT):
                raise CaseError(f"goal of {w['name']} must be 'accept' or 'reject'")
            knows = 1 << claim
            for name in w["knows"]:
                knows |= 1 << index[name]
            witnesses.append(Witness(w["name"], w["goal"], knows))
    except KeyError as e:
        raise CaseError(f"missing field or unknown argument: {e}") from e
    except (TypeError, ValueError) as e:
        raise CaseError(str(e)) from e
    known = 0
    for w in witnesses:
        known |= w.knows
    if known != (1 << len(ids)) - 1:
        missing = [n for n in ids if not known >> index[n] & 1]
        raise CaseError(f"no witness knows: {', '.join(missing)}")
    return Case(att, witnesses, claim, ids, list(data["arguments"].values()),
                data.get("title", ""), data.get("lesson", ""))


def load(path):
    with open(path, encoding="utf-8") as f:
        try:
            return from_dict(json.load(f))
        except json.JSONDecodeError as e:
            raise CaseError(f"not valid JSON: {e}") from e
