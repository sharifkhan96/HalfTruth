// The same rules as logic.py, spin.py and question.py. tests/test_report.py compares them.
const Rules = (() => {
  const bits = m => { const r = []; for (let i = 0; m >> i; i++) if (m >> i & 1) r.push(i); return r; };
  function fixpoint(att, present, mayEnter, counts) {
    let result = 0;
    for (;;) {
      let beaten = 0, next = result;
      for (const x of bits(present)) if (att[x] & result) beaten |= 1 << x;
      for (const x of bits(mayEnter)) if (!(att[x] & counts & ~beaten)) next |= 1 << x;
      if (next === result) return result;
      result = next;
    }
  }
  const accepted = (att, t) => fixpoint(att, t, t, t);
  function proven(att, t, closed, claim) {
    if (fixpoint(att, t, t & closed, t) >> claim & 1) return true;
    if (!(fixpoint(att, t, t, t & closed) >> claim & 1)) return false;
    return null;
  }
  const ruling = (c, t) => accepted(c.att, t) >> c.claim & 1 ? "accept" : "reject";
  function volunteer(c, w, table) {
    const own = bits(w.knows & ~table);
    for (const a of own) if (ruling(c, table | 1 << a) === w.goal) return table | 1 << a;
    for (let i = 0; i < own.length; i++) for (let j = i + 1; j < own.length; j++) {
      const t = table | 1 << own[i] | 1 << own[j];
      if (ruling(c, t) === w.goal) return t;
    }
    return ruling(c, table | w.knows) === w.goal ? table | w.knows : table;
  }
  function debate(c, table = 0) {
    table |= 1 << c.claim;
    for (let quiet = 0, turn = 0; quiet < c.witnesses.length; turn++) {
      const w = c.witnesses[turn % c.witnesses.length];
      const next = ruling(c, table) === w.goal ? table : volunteer(c, w, table);
      quiet = next === table ? quiet + 1 : 0;
      table = next;
    }
    return table;
  }
  function answer(c, w, table, x) {
    const options = bits(c.att[x] & w.knows & ~table);
    if (!options.length) return null;
    const good = options.find(o => ruling(c, table | 1 << o) === w.goal);
    return good === undefined ? options[0] : good;
  }
  return { bits, accepted, proven, ruling, debate, answer };
})();
if (typeof module !== "undefined") module.exports = Rules;
