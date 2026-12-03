#!/usr/bin/env python3
"""Player text cues: which phrase the teacher is talking about at each moment of a voice note.

    python3 scripts/cues.py 22            # show the proposed cues for Day 22 with the transcript around each
    python3 scripts/cues.py 22 --write    # save them to data/cues.json (after checking)

A cue [t, "b.s.i"] means: from second t of that note, the full-screen player shows phrase b.s.i
(its WhatsApp text, harakat form, transliteration and meaning) until the next cue.
Cues come from data/clips.json: exact clips start 1 s before the teacher says the phrase,
approximate ("≈") clips at their estimated start. Out-of-order or far-off ones are dropped.
Hand fixes go in data/cues.json directly; --write keeps a day's "fix" entries.
"""
import json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")
LEAD = 1.0  # show the text a moment before he says it


def load(n):
    p = os.path.join(DATA, n)
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else {}


def propose(day):
    d = json.load(open(os.path.join(DATA, "days", f"day{day:02d}.json"), encoding="utf-8"))
    C = load("clips.json").get(str(day), {}).get("items", {})
    order, items = [], {}
    for bi, b in enumerate(d["blocks"]):
        for si, s in enumerate(b["sections"]):
            for ii, it in enumerate(s["items"]):
                k = f"{bi}.{si}.{ii}"
                order.append(k)
                items[k] = it
    per, dropped = {}, []
    for k in order:
        c = C.get(k)
        if not c:
            dropped.append((k, "no clip"))
            continue
        t = round(max(0.0, c["s"] - (0 if c.get("approx") else LEAD)), 2)
        L = per.setdefault(c["f"], [])
        if L and t <= L[-1][0]:  # taught in order: a clip earlier than the phrase before it is a mis-match
            dropped.append((k, f"out of order in {c['f']} at {c['s']}"))
            continue
        L.append([t, k, 1 if c.get("approx") else 0])
    return d, items, per, dropped


def words(f):
    p = os.path.join(DATA, "transcripts", f + ".json")
    if not os.path.exists(p):
        return []
    return [w for seg in json.load(open(p, encoding="utf-8")) for w in seg.get("w", [])]


def main():
    day = int(sys.argv[1])
    d, items, per, dropped = propose(day)
    for f, L in per.items():
        W = words(f)
        print(f"\n== {f}")
        for t, k, ap in L:
            it = items[k]
            heard = "".join(w[2] for w in W if t - 0.5 <= w[0] < t + 6)
            print(f"{t:7.2f} {'≈' if ap else ' '} {k:7} {it['ar']:<34} | {it['en'][:34]:<34} | {heard.strip()[:70]}")
    for k, why in dropped:
        print(f"DROPPED {k} {items[k]['ar']} ({why})")
    if "--write" in sys.argv:
        cues = load("cues.json")
        old = cues.get(str(day), {})
        new = {f: [[t, k] for t, k, _ in L] for f, L in per.items()}
        fix = old.get("fix", {})
        moved = {k for L in fix.values() for _, k in L if k}
        for f in new:  # a fixed phrase leaves wherever the clips put it
            new[f] = [c for c in new[f] if c[1] not in moved]
        for f, L in fix.items():  # hand fixes win: [t, key] (key null = remove the cue at t; t null = drop the phrase)
            new.setdefault(f, [])
            for t, k in L:
                if t is None:  # [null, key]: the teacher doesn't really go through this phrase
                    continue
                new[f] = [c for c in new[f] if abs(c[0] - t) > 0.01] + ([[t, k]] if k else [])
            new[f].sort()
        new = {f: L for f, L in new.items() if L}
        cues[str(day)] = {"cues": new, **({"fix": old["fix"]} if old.get("fix") else {})}
        json.dump(dict(sorted(cues.items(), key=lambda x: int(x[0]))), open(os.path.join(DATA, "cues.json"), "w", encoding="utf-8"),
                  ensure_ascii=False, indent=1)
        print(f"Day {day}: {sum(len(v) for v in new.values())} cues saved")


if __name__ == "__main__":
    main()
