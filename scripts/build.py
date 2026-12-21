"""Stitch every day in data/days/*.json into ONE page: docs/index.html (audio in docs/audio/)

Training videos (YouTube): data/videos.json. Cheat sheets (chart pages from the PDFs, as tables): data/cheatsheets.json. Course PDFs: list them in data/materials.json and put the files (plus a first-page .jpg) in docs/materials/.

Add a new day: drop data/days/dayNN.json in (same format), put its voice notes in docs/audio/, run
    python3 scripts/build.py

Day JSON:
{ "day": 4, "icon": "people", "title": "...", "arTitle": "...", "ta": "...", "keys": [...],
  "guide": {"title":..,"rows":[{ar,head,en,ta}]}?, "activity": {"items":[{"ta":..,"en":..}], "hint": ..}?,
  "blocks": [            # one block = one WhatsApp text message (or several sent in a row)
    { "intro": ["AUD-x.mp3"],        # voice notes sent BEFORE the text (optional)
      "audio": ["AUD-y.mp3", ...],   # voice notes sent AFTER the text, in chat order
      "split": [12, 11, ...],        # optional: phrases each voice note covers (else shared by length)
      "sections": [ {title, ar, ta, note?, grid?, items:[{ar,ten,tta,en,tm,w,tag?,key?}]} ] } ] }
Colour groups in ar/ten/tta/w: [r:A|B] red, [b:A|B] blue, [g:A|B] green  (same colour = same meaning).
"""
import glob, json, os, subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")
DOCS = os.path.join(ROOT, "docs")
AUDIO = os.path.join(DOCS, "audio")
ICONS = {"wave", "people", "pray", "calendar", "numbers", "clock", "hand", "food", "no", "compass", "question", "book"}


def dur(f):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                          "-of", "csv=p=0", os.path.join(AUDIO, f)], capture_output=True, text=True).stdout
    return round(float(out.strip()), 1)


WA = json.load(open(os.path.join(DATA, "whatsapp.json"), encoding="utf-8")) if os.path.exists(os.path.join(DATA, "whatsapp.json")) else {}
CUES = json.load(open(os.path.join(DATA, "cues.json"), encoding="utf-8")) if os.path.exists(os.path.join(DATA, "cues.json")) else {}
CLIPS = json.load(open(os.path.join(DATA, "clips.json"), encoding="utf-8")) if os.path.exists(os.path.join(DATA, "clips.json")) else {}
# Scene pictures (characters acting out a phrase): {day: {"block.sec.item": "dNN-b-s-i.webp"}}, files in docs/pics/
PICS = json.load(open(os.path.join(DATA, "pics.json"), encoding="utf-8")) if os.path.exists(os.path.join(DATA, "pics.json")) else {}


def prepare(path):
    d = json.load(open(path, encoding="utf-8"))
    if "sections" in d and "blocks" not in d:  # a day already laid out (sections used as they are)
        page = {k: d[k] for k in ("day", "icon", "title", "arTitle", "ta", "keys", "guide", "activity", "sections") if k in d}
        if page.get("icon") not in ICONS:
            page["icon"] = "book"
        used = [i["audio"]["file"] for s in page["sections"] for i in s["items"] if "audio" in i]
        return page, used
    C = CLIPS.get(str(d["day"]), {"items": {}, "splits": {}})
    W = WA.get(str(d["day"]), {})
    P = PICS.get(str(d["day"]), {})
    total_audio = sum(len(b.get("intro", [])) + len(b.get("audio", [])) for b in d["blocks"])
    n, sections, used, bykey = 0, [], [], {}
    for bi, b in enumerate(d["blocks"]):
        secs = [dict(s, items=[dict(it) for it in s["items"]]) for s in b["sections"]]
        for si, s in enumerate(secs):  # teacher's own pronunciation, cut from his voice note
            for ii, it in enumerate(s["items"]):
                bykey[f"{bi}.{si}.{ii}"] = it
                wa = W.get(f"{bi}.{si}.{ii}")
                if wa:  # the teacher's original WhatsApp text, as typed
                    it["wa"] = wa
                pic = P.get(f"{bi}.{si}.{ii}")
                if pic and os.path.exists(os.path.join(ROOT, "docs", "pics", pic)):
                    it["pic"] = pic  # scene picture: characters acting the phrase out
                c = C["items"].get(f"{bi}.{si}.{ii}")
                if c:
                    it["clip"] = {"f": c["f"], "s": c["s"], "e": c["e"]}
                    if c.get("approx"):
                        it["clip"]["a"] = 1
                    if c.get("w") and len(c["w"]) == len(it.get("w", [])):
                        it["clip"]["w"] = c["w"]  # per-word clips, aligned with the word-by-word rows
        for s in secs:
            for it in s["items"]:
                assert it.get("w"), f"Day {d['day']}: missing word-by-word for {it.get('ar')}"
            if s.get("poster") and not os.path.exists(os.path.join(ROOT, "docs", "pics", "posters", s["poster"])):
                print("WARNING missing poster in docs/pics/posters:", s["poster"])
                del s["poster"]
        for f in b.get("intro", []):
            n += 1
            used.append(f)
            secs[0]["items"].insert(0, {"audio": {"file": f, "n": n, "of": total_audio, "dur": dur(f),
                                                  "label": "Introduction · listen first"}})
        auds = b.get("audio", [])
        if auds:
            flat = [(si, ii) for si, s in enumerate(secs) for ii, it in enumerate(s["items"]) if "audio" not in it]
            N = len(flat)
            durs = [dur(f) for f in auds]
            split = b.get("split") or C["splits"].get(str(bi))
            if split:
                cuts, c = [], 0
                for k in split:
                    c += k
                    cuts.append(min(c, N))
            else:
                tot, c, cuts = sum(durs), 0, []
                for k, x in enumerate(durs):
                    c += x
                    lo = (cuts[-1] if cuts else 0) + 1
                    hi = N - (len(durs) - k - 1)
                    cuts.append(max(lo, min(hi, round(N * c / tot))))
            cuts[-1] = N
            inserts, prev = [], 0
            for f, x, cut in zip(auds, durs, cuts):
                n += 1
                used.append(f)
                # the note goes BEFORE the phrases it explains: listen first, then scroll through the words
                si, ii = flat[prev]
                cnt = cut - prev
                label = f"Explains the {cnt} phrases below" if cnt > 1 else "Explains the phrase below"
                inserts.append((si, ii, {"audio": {"file": f, "n": n, "of": total_audio, "dur": x, "label": label}}))
                prev = cut
            for si, ii, a in sorted(inserts, key=lambda t: (t[0], t[1]), reverse=True):
                secs[si]["items"].insert(ii, a)
        sections += secs
    page = {k: d[k] for k in ("day", "icon", "title", "arTitle", "ta", "keys", "guide", "activity") if k in d}
    if page.get("icon") not in ICONS:
        page["icon"] = "book"
    page["sections"] = sections
    # full-screen player text: which phrase the teacher is on at each second of a note (data/cues.json)
    cues = {}
    for f, L in CUES.get(str(d["day"]), {}).get("cues", {}).items():
        for t, k in L:
            it = bykey.get(k)
            assert it, f"Day {d['day']}: cue {k} in {f} is not a phrase"
            c = {"ar": it["ar"], "ten": it.get("ten", ""), "en": it["en"]}
            if it.get("wa"):
                c["wa"] = it["wa"]["ar"]
            cues.setdefault(f, []).append([t, c])
    if cues:
        page["cues"] = cues
    return page, used


# ---------- Verbs & nouns page (data/vocab.json) ----------
import re
_HARAKAT = re.compile("[\u064B-\u0652\u0670\u0640]")


def vnorm(t):
    t = _HARAKAT.sub("", t)
    t = re.sub("[أإآٱ]", "ا", t).replace("ة", "ه").replace("ى", "ي").replace("چ", "ك")
    t = re.sub("[؟?!.,،…()]", " ", t)
    out = []
    for w in t.split():
        for pre in ("وال", "بال", "فال", "لل", "ال"):
            if w.startswith(pre) and len(w) - len(pre) >= 2:
                w = w[len(pre):]
                break
        out.append(w)
    return " ".join(out)


def unmark(t):  # [r:A|B] -> "A B" (every alternative)
    return re.sub(r"\[[rbg]:([^\]]*)\]", lambda m: " " + m.group(1).replace("|", " ") + " ", t)


def vocab(days):
    """Fill in, for each word: the days it appears on (d), its first phrase (ex) and the teacher saying it (clip).
    Every Arabic form listed for a word must appear in the lessons (never invent words): warn otherwise."""
    path = os.path.join(DATA, "vocab.json")
    if not os.path.exists(path):
        return []
    V = json.load(open(path, encoding="utf-8"))
    cards = []  # (day, card index, item, " text ", [(row text, clip)])
    for d in days:
        c = 0
        for s in d["sections"]:
            for it in s["items"]:
                if "audio" in it:
                    continue
                wc = (it.get("clip") or {}).get("w") or []
                rows = [(" " + vnorm(unmark(r[0])) + " ", (it["clip"]["f"], wc[k][0], wc[k][1]) if k < len(wc) and wc[k] else None)
                        for k, r in enumerate(it["w"])]
                text = " " + vnorm(unmark(it["ar"])) + " | " + " | ".join(r for r, _ in rows) + " "
                notes = " " + vnorm(" | ".join([r[1] for r in it["w"] if isinstance(r[1], str)] + [s["note"] if isinstance(s.get("note"), str) else ""])) + " "  # "(lesson: …)" notes
                cards.append((d["day"], c, it, text, rows, notes))
                c += 1
    wpics_path = os.path.join(DATA, "word_pics.json")  # Gemini picture per word (scripts/add_word_pics.py)
    wpics = json.load(open(wpics_path, encoding="utf-8")) if os.path.exists(wpics_path) else {}
    bad = 0
    for e in V:
        if e["ar"] in wpics:
            e["pic"] = wpics[e["ar"]]
        keys = [e["ar"]] + [x["ar"] for x in e.get("forms", []) + e.get("more", [])] + e.get("m", [])
        own_keys = [k for k in dict.fromkeys(" " + vnorm(k) + " " for k in keys) if k.strip()]
        if e.get("lesson"):  # the formal lesson word: checked, but not used to place the word on days
            keys += e["lesson"]["ar"].split("/")
        keys = [k for k in dict.fromkeys(" " + vnorm(k) + " " for k in keys) if k.strip()]
        head = keys[0]
        hits = [x for x in cards if any(k in x[3] for k in own_keys)]
        shown = keys[1:] if len(keys) > 1 else keys  # the headword may be the plain form of a lesson word (قَلْبَكْ -> قَلْبْ)
        if not hits:
            print(f"WARNING vocab: {e['ar']} ({e['en']}) is not in any lesson")
            bad += 1
        for k in shown:
            if not any(k in x[3] or k in x[5] for x in cards):
                print(f"WARNING vocab: {k.strip()} ({e['en']}) is not in any lesson")
                bad += 1
        e["d"] = sorted({x[0] for x in hits})
        if hits:
            own = [x for x in hits if head in x[3]] or hits  # an example with the word itself, else with one of its forms
            first = min(own, key=lambda x: (x[0], x[1]))
            e["ex"] = {"day": first[0], "id": f"d{first[0]}-{first[1]}", "ar": first[2]["ar"], "en": first[2]["en"]}
        clips = [(r == head, x[0], cl) for x in hits for r, cl in x[4] if cl and any(r == k for k in own_keys)]
        if clips:
            best = sorted(clips, key=lambda t: (not t[0], t[1]))[0]
            e["clip"] = list(best[2])
        e.pop("m", None)
    print(f"Verbs & nouns: {sum(e['k'] == 'v' for e in V)} verbs, {sum(e['k'] == 'n' for e in V)} nouns, {sum(e['k'] == 'a' for e in V)} describing words"
          f", {sum(1 for e in V if 'pic' in e)} with a picture"
          f", {sum(1 for e in V if 'clip' in e)} with the teacher's word clip" + (f", {bad} WARNINGS" if bad else ""))
    return V


def main():
    days, used = [], []
    for p in sorted(glob.glob(os.path.join(DATA, "days", "day*.json"))):
        page, u = prepare(p)
        days.append(page)
        used += u
        cards = sum(1 for s in page["sections"] for i in s["items"] if "audio" not in i)
        print(f"Day {page['day']:>2}: {cards:>3} phrases, {len(u)} voice notes")
    days.sort(key=lambda d: d["day"])
    tpl = open(os.path.join(ROOT, "src", "app.html"), encoding="utf-8").read()
    vids = json.load(open(os.path.join(DATA, "videos.json"), encoding="utf-8")) if os.path.exists(os.path.join(DATA, "videos.json")) else []
    mats = json.load(open(os.path.join(DATA, "materials.json"), encoding="utf-8")) if os.path.exists(os.path.join(DATA, "materials.json")) else []
    sheets = json.load(open(os.path.join(DATA, "cheatsheets.json"), encoding="utf-8")) if os.path.exists(os.path.join(DATA, "cheatsheets.json")) else []
    for sh in sheets:
        for r in sh["rows"]:
            for c in sh["cols"]:
                if c.get("t") and r.get(c["k"]) and not r.get(c["t"]):
                    print(f"WARNING cheat sheet {sh['id']}: no transliteration for {r[c['k']]}")
    for m in mats:  # course PDFs live in docs/materials/ (published next to the page)
        f = os.path.join(DOCS, "materials", m["file"])
        if os.path.exists(f):
            m["size"] = os.path.getsize(f)
        else:
            print("WARNING missing material in docs/materials:", m["file"])
    body = (tpl.replace("__DATA__", json.dumps(days, ensure_ascii=False, separators=(",", ":")))
               .replace("__MATERIALS__", json.dumps(mats, ensure_ascii=False, separators=(",", ":")))
               .replace("__SHEETS__", json.dumps(sheets, ensure_ascii=False, separators=(",", ":")))
               .replace("__VIDEOS__", json.dumps(vids, ensure_ascii=False, separators=(",", ":")))
               .replace("__VOCAB__", json.dumps(vocab(days), ensure_ascii=False, separators=(",", ":")))
               .replace("__OFFLINE__", json.dumps(offline_files(), separators=(",", ":"))))
    # "Last updated" stamp at the end of the side menu: build time in UAE time (Asia/Dubai)
    from datetime import datetime
    from zoneinfo import ZoneInfo
    now = datetime.now(ZoneInfo("Asia/Dubai"))
    body = (body.replace("__BUILT_ISO__", now.isoformat(timespec="minutes"))
                .replace("__BUILT__", now.strftime("%d %b %Y, %I:%M %p").replace(" 0", " ").lstrip("0")))
    missing = [f for f in used if not os.path.exists(os.path.join(AUDIO, f))]
    if missing:
        print("WARNING missing audio in docs/audio:", ", ".join(missing))
    # docs/index.html: full standalone page (GitHub Pages / open locally)
    page = ('<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n'
            '<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">\n'
            '<style>:root{box-sizing:border-box;padding-top:env(safe-area-inset-top,0px);padding-bottom:env(safe-area-inset-bottom,0px)}'
            'body{margin:0;font:14px -apple-system,BlinkMacSystemFont,sans-serif}img{max-width:100%}[hidden]{display:none!important}</style>\n'
            '<link rel="icon" href="favicon.ico" sizes="16x16 32x32 48x48">\n'
            '<link rel="icon" href="favicon.svg" type="image/svg+xml">\n'
            '<link rel="icon" href="favicon-32.png" type="image/png" sizes="32x32">\n'
            '<link rel="icon" href="icon-192.png" type="image/png" sizes="192x192">\n'
            '<link rel="apple-touch-icon" href="apple-touch-icon.png">\n'
            '<meta name="theme-color" content="#2b2f6b">\n'
            '<link rel="manifest" href="manifest.webmanifest">\n'
            '<meta name="mobile-web-app-capable" content="yes">\n'
            '<meta name="apple-mobile-web-app-capable" content="yes">\n'
            '<meta name="apple-mobile-web-app-title" content="Arabic Hub">\n'
            '<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">\n'
            '</head>\n<body>\n' + body + '\n</body>\n</html>\n')
    open(os.path.join(DOCS, "index.html"), "w", encoding="utf-8").write(page)
    write_pwa()
    # dist/artifact.html: same page without the document wrapper (for a claude.ai Artifact)
    os.makedirs(os.path.join(ROOT, "dist"), exist_ok=True)
    open(os.path.join(ROOT, "dist", "artifact.html"), "w", encoding="utf-8").write(body)
    print(f"{len(days)} days, {len(used)} voice notes, {len(mats)} materials, {len(sheets)} cheat sheets -> docs/index.html")


# ---------- Installable app + offline (PWA), 2026-12-15 ----------
# docs/manifest.webmanifest makes the site installable; docs/sw.js (from src/sw.js) is the service worker.
# Every audio note, picture and PDF is listed with a short content hash: the page saves the files for offline
# use (pictures always, audio / PDFs after "Download for offline") and the service worker drops a saved copy
# whose hash no longer matches. So new days and redone pictures are picked up on their own; nothing to bump.
def _h(path):
    import hashlib
    return hashlib.sha1(open(path, "rb").read()).hexdigest()[:10]


def offline_files():
    """{"pics": [[path, hash, bytes]], "audio": [...], "pdf": [...]} for every file the page can show or play."""
    groups = {"pics": [], "audio": [], "pdf": []}
    for full in sorted(glob.glob(os.path.join(DOCS, "pics", "**", "*.webp"), recursive=True)) + sorted(glob.glob(os.path.join(DOCS, "materials", "*.jpg"))):
        groups["pics"].append(full)
    groups["audio"] = sorted(glob.glob(os.path.join(AUDIO, "*.mp3")))
    groups["pdf"] = sorted(glob.glob(os.path.join(DOCS, "materials", "*.pdf")))
    return {k: [[os.path.relpath(f, DOCS).replace(os.sep, "/"), _h(f), os.path.getsize(f)] for f in v] for k, v in groups.items()}


SHELL_FILES = ["manifest.webmanifest", "favicon.svg", "favicon.ico", "favicon-32.png", "icon-192.png", "icon-512.png", "apple-touch-icon.png"]


def write_pwa():
    import hashlib
    manifest = {
        "name": "Arabic Hub Lessons", "short_name": "Arabic Hub",
        "description": "Gulf Arabic lessons with the teacher's voice notes, offline too.",
        "id": "./", "start_url": "./", "scope": "./", "display": "standalone", "orientation": "portrait",
        "background_color": "#eef3f2", "theme_color": "#2b2f6b", "lang": "en",
        "icons": [{"src": "icon-192.png", "sizes": "192x192", "type": "image/png"},
                  {"src": "icon-512.png", "sizes": "512x512", "type": "image/png"},
                  {"src": "favicon.svg", "sizes": "any", "type": "image/svg+xml"}],
        "shortcuts": [{"name": "Activity tracker", "url": "./#tracker"}, {"name": "Verbs & nouns", "url": "./#words"},
                      {"name": "Quiz", "url": "./#quiz"}, {"name": "Offline & install", "url": "./#offline"}]}
    open(os.path.join(DOCS, "manifest.webmanifest"), "w", encoding="utf-8").write(json.dumps(manifest, ensure_ascii=False, indent=1) + "\n")
    files = {p: h for g in offline_files().values() for p, h, _ in g}
    tpl = open(os.path.join(ROOT, "src", "sw.js"), encoding="utf-8").read()
    ver = hashlib.sha1((tpl + json.dumps(files, sort_keys=True) + "".join(_h(os.path.join(DOCS, f)) for f in SHELL_FILES)).encode()).hexdigest()[:10]
    sw = (tpl.replace("__VERSION__", ver).replace("__SHELL__", json.dumps(SHELL_FILES))
             .replace("__FILES__", json.dumps(files, separators=(",", ":"))))
    open(os.path.join(DOCS, "sw.js"), "w", encoding="utf-8").write(sw)
    print(f"PWA: sw.js version {ver}, {len(files)} offline files")


if __name__ == "__main__":
    main()
