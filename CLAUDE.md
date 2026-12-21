# CLAUDE.md: standing instructions for this repo

This repo is **Najeem's Gulf Arabic study site** for the Riyas *Arabic Language Hub* WhatsApp course (Oct 08 module). Najeem is a learner whose first language is Tamil. Read this whole file before you change anything. It records what Najeem has asked for so far, so they never have to repeat it.

> **Keep this file current.** If you add or change a feature, a workflow, a data format or a rule Najeem gives you, update CLAUDE.md (and README.md where it covers the same thing) **in the same commit**. A future session only knows what is written here.

---

## 1. Golden rules

1. **Push straight to `main`.** Every change Najeem asks for gets committed and pushed directly to `main` of `najeem99/arabic-hub-lessons`. No pull requests, no waiting for review. (Standing rule since 2026-11-10.) If your session was given a feature branch, still land the work on `main`: commit, then `git push origin HEAD:main` (rebase on `origin/main` first).
2. **GitHub Pages is the real site.** Najeem uses https://najeem99.github.io/arabic-hub-lessons/ (served from `docs/` on `main`). The claude.ai artifact study page (https://claude.ai/artifact/RRVLCZktK9fatoRHQBgX67) is optional; update it only if asked.
3. **Always rebuild before committing.** `python3 scripts/build.py` regenerates `docs/index.html`. Never hand-edit `docs/index.html`: edit `src/app.html` or `data/*` and rebuild. Commit the source change and the rebuilt `docs/index.html` together.
4. **Check the deploy.** After pushing, check the GitHub Actions run *pages build and deployment* for your commit. `najeem99.github.io` is blocked from the cloud container, so the Actions run is the only check. If the run ends "abandoned" or never starts (happened 2026-11-09), push again (any small real change) to trigger a fresh deploy.
5. **Gulf / UAE Arabic only.** Gulf form first; the course's formal word stays visible next to it. See section 3.
6. **Never invent lesson content.** Phrases, words and activities come from the teacher's messages and PDFs only.
7. **Pull first.** Other sessions push to `main` too. `git fetch origin main && git rebase origin/main` before you start and before you push. On a conflict in `docs/index.html`, take either side and just rebuild.
8. **Keep the course material private.** The voice notes and lesson text belong to the Arabic Language Hub. Do not post them anywhere outside this repo and Najeem's own pages.

---

## 2. What the site is

One page (`docs/index.html`) built from `src/app.html` + the JSON in `data/`. Phone layout at every screen width (desktop uses the same compact layout, narrow column). Features, all of which Najeem asked for:

| Area | What it does | Notes |
|---|---|---|
| **Day tabs / side menu** | One tab per lesson day, **newest day first** (tabs, menu, quiz picker, materials). Hash `#day-N`. In the side menu's "Menu · all days" list the **days come first**; Tracker, Quiz, Materials, Cheat sheets and On the go sit **below the days** under a "Tracker · Quiz · Words · Materials · Sheets · Offline · Settings" divider (2026-11-19; Tracker added 2026-12-01; "Install & offline" 2026-12-15; "Settings" last, 2026-12-21). | Najeem mostly studies the latest day. |
| **Phrase cards** | Arabic with full harakat, English + Tamil transliteration, English + Tamil meaning, expandable **word-by-word**, colour groups for interchangeable words. | |
| **Voice notes** | Teacher's notes placed **before** the phrases they explain ("Explains the N phrases below"). | Najeem plays audio first, then scrolls through the words. |
| **Teacher says it** | Per-phrase button that plays just that moment of the voice note (from `data/clips.json`). Dashed "≈" = approximate clip. | |
| **Word clips** | A ▶ beside each row of "Word by word" plays the teacher saying just that word (`"w"` list in a clip, one `[s, e]` or `0` per word row; only on exact phrase clips). Summary reads "Word by word · ▶ hear each word". | Najeem asked for audio cut for each word (2026-11-19). |
| **Scene pictures** | A cartoon picture above a phrase card showing the recurring characters (Saeed, Mariam, Ravi) acting the line out, empty speech bubble, no text. Tap it to hear the teacher say the phrase. Side-menu chip "🖼️ Pictures on/off" (`alh-pics`). Only dialogue phrases (not single-word `grid` sections). | Najeem asked for them (2026-11-25), made with **Google Gemini**. See section 5 "Scene pictures". |
| **Teacher's posters** | When the teacher sends an image poster with a day, it shows below that section's cards ("🖼️ Teacher's poster · tap to open full size"). Set `"poster": "dNN-k.webp"` on the section in `data/days/dayNN.json`; the file goes in `docs/pics/posters/` (720 px wide WebP, saved offline with the other pictures). A poster that lists words (e.g. Day 31's خَلِّي forms) also gets its own `grid` section. Hidden in Audio only. | Najeem asked for posters on their days (2026-12-21). |
| **WhatsApp text** | Shows the phrase exactly as the teacher typed it (no harakat) with his transliteration lines (`data/whatsapp.json`). **Open by default** on every card; the green "WhatsApp text ▴" button hides it (▾ shows it again), per card, not remembered. | Najeem asked for it open by default (2026-12-21). |
| **Collapsible sections** | Each day's numbered sections fold; side-menu sections fold (`alh-drfold`). | Everything collapsible, collapsed by default where it's a list of sheets. |
| **Audio only** | Toggle (like the theme toggle) hiding lesson text, keeping voice notes; plays notes back to back with a chime. | `alh-audio-only` |
| **Mini player** | Bottom bar shown **the moment any audio starts** (voice note, "Teacher says it" clip, word clip, Words-page clip; also while a note is paused part-way or its "Audio x of y" is being announced). Its round button **only toggles play/pause**; for a note, tapping the title area (with ^ chevron) opens the full-screen player; for a clip ("Teacher says · <phrase>", no chevron, `clipInfo`) it scrolls back to the card; ✕ stops. | Don't change this split again. Najeem asked for it on every audio (2026-12-21). |
| **Full-screen player** | Built for **driving**: big controls, play/pause, ±5 s skip, previous/next note, previous/next day, speed, Repeat (➡️ off, 🔂 audio, 📅 day; `alh-repeat`), shows and speaks "Day N · Audio x of y" and the day + topic when a new day starts. | Keep controls large and simple. |
| **Lesson text in the big player** | Full-screen player only: a white card in the centre shows the phrase the teacher is talking about **right now**: the WhatsApp text as he typed it (big), the harakat form, transliteration and English. It changes as the note plays ("Coming up" + first phrase, dimmed, before he starts). The day disc hides while the card shows. Days without cues show the old disc. | Najeem asked for it (2026-12-03), so they can glance at the spelling while listening. Timings: `data/cues.json`, checked **day by day** (section 4 step 4b). |
| **Volume boost** | WhatsApp notes are quiet (~-30 dB), so notes and teacher clips play through Web Audio: gain **Normal / 2× / 3× / 4×** (default 3×, `alh-boost`) → compressor/limiter so it never clips. Set in the full-screen player (🔊 Volume row) or the side-menu chip "🔊 Boost". The spoken "Day N · topic" announcement is softer (`ANN_VOL` = 0.45). | A note is only routed through Web Audio once Boost is above Normal. If audio stops when the phone locks, Normal is the fallback. |
| **Screen stays on** | Wake Lock while audio plays (muted looping video fallback for iPhone), released 12 s after stopping. | |
| **Headphone / car buttons** | Media Session: next/prev track changes note (crosses days), play/pause, ±5 s seek, lock-screen title. | |
| **Scroll progress bar** | Thin bar under the sticky header, reaches the end at page bottom. | |
| **Search** | Across all days in Arabic (harakat optional), sound, English or Tamil; results jump to the card. | |
| **Quiz** | Across one or more days; score, streak, review of misses. Hash `#quiz`. | |
| **Materials** | Course PDFs in **one list by the date shared** (newest first; toggle Newest/Oldest first: `alh-msort2`; each card shows "📅 date"; no separate "Course outline & reference" group, 2026-11-19), in-page reader with prev/next in the same order + training videos on YouTube. Hash `#materials`. Days link to their "Lesson PDF" / "Training video". | Najeem wants them openable in any order. |
| **🔤 Verbs & nouns** (`#words`) | Every verb, noun and **describing word** (adjective, `k: "a"`, added 2026-12-08) from all lesson days (no pronouns, numbers, colours, or intensifiers like وَايِدْ / شْوَيّْ): Verbs / Nouns / Describing words toggle, a **Gemini picture** of the word on top of its card (tap = teacher's clip; hidden by the 🖼️ Pictures chip), search (Arabic without harakat, sound, English, Tamil), order By topic or Newest day first (`alh-wsort`, `alh-wkind`), 🙈 Hide Arabic test. Each word: Gulf form first + "Lesson / formal word", English + Tamil-letter transliteration, English + Tamil meaning, verb forms seen in the lessons / noun plurals, 💡 memory trick, Day chips, example phrase (tap = jump to the card), ▶ teacher's word clip. Side-menu entry, tab and hero chip. | Najeem asked for it (2026-12-01). Data `data/vocab.json`; see section 5 "Verbs & nouns". |
| **📋 Cheat sheets** (`#sheets`) | **Essentials only**: pronouns, possessive endings, and the tense charts from the live-class PPTs (past, present, future, past continuous, the practice answer keys, a past · present · future table), laid out **like the PPT slides** (verb شَرَبْ, order he/they/she · you · I/we). | Every sheet starts **collapsed**; Open all / Close all; filter by topic; 🙈 Hide Arabic to self-test; link to the source PDF page. |
| **🚶 On the go** (`#onthego`) | Practical sheets: everyday phrases from the lessons (I'm at work, I'm coming now…), numbers, ordinals, days, time, directions, greetings, plurals. | Numbers belong here, **not** in Cheat sheets. |
| **✅ Activity tracker** (`#tracker`) | One card per lesson day (newest first) with tick buttons: 🎧 Listened (shows notes played), 📖 Learned, 🗣️ Said out loud, 🔖 Activity (only days with an `activity`), 🎯 Quiz, 🔁 Revised. Each tick stores the date (`alh-track` = `{day: {item: "YYYY-MM-DD"}}`), summary "N of M days fully done", filter All / Still to do / Done (`alh-tkf`), "Day N all done" toast. Side-menu entry under the days, side-menu "This day" list jumps to a day's card, ✅ Tracker chip in the hero. Items list = `TRACK` in `src/app.html`. | Najeem asked for it (2026-12-01); browser-only, per phone. |
| **Last updated stamp** | Last line of the side menu: "Last updated · 15 Nov 2026, 11:07 PM (UAE time)". `build.py` fills `__BUILT__` / `__BUILT_ISO__` in `src/app.html` with the build time in Asia/Dubai. | Najeem uses it to see whether a deploy went live. Every rebuild changes it, so always rebuild right before committing. |
| **📲 Install & offline** (`#offline`) | Installable app (PWA): `docs/manifest.webmanifest` + service worker `docs/sw.js`, both **written by `build.py`** (`write_pwa()`; template `src/sw.js`). The `#offline` page has an Install button (Chrome's install prompt; Safari gets "Share → Add to Home Screen"), and per group (🖼️ Pictures · 🎧 Voice notes · 📄 PDFs) how many files are saved, a Download button, "Download everything" with a progress bar + Stop, and Remove saved files. Pictures (scene, word, PDF covers) save by themselves; audio/PDFs after a Download (`alh-offline` = `{audio:1, pdf:1}`), after which **new/changed files save by themselves** each time the site opens online. A voice note played online is kept too. Side-menu entry at the bottom, hero chip "📲 Install & offline". | Najeem asked for it (2026-12-15) to learn with no internet. **Nothing to bump**: `build.py` lists every `docs/audio/*.mp3`, `docs/pics/**/*.webp`, `docs/materials/*.jpg/.pdf` with a 10-char content hash (`OFFLINE` in the page, `FILES` in sw.js); the sw.js version is a hash of those, so a new day or redone picture makes a new service worker that drops stale copies. Caches: `alh-shell-<ver>` (page, network-first with a 4 s timeout so deploys show), `alh-media` (files under `path?v=hash`, byte ranges served for `<audio>`), `alh-ext` (Google Fonts, pdf.js). Registration is skipped inside iframes (the claude.ai artifact). |
| **⚙️ Settings** (`#settings`) | **Refresh the whole app**: checks the site is reachable, deletes the saved page (`alh-shell-*`), unregisters the service worker and reloads with `?fresh=…` so new days show at once (progress + saved downloads kept). **Full reset** (tap twice) also deletes `alh-media`/`alh-ext`; they save again by themselves. "Tell me when new lessons are out" (`alh-updchk`, default on): on open / return to the app (max every 15 min) the live page's `drBuilt` time is compared with this copy's and a top bar "🆕 New lessons are out · 🔄 Refresh" shows if newer. Display chips (theme, pictures, audio only, boost, hide meanings) mirror the side-menu chips. `sw.js` sends `?check=` / `?fresh=` page requests straight to the network. Side-menu entry (last), hero chip. | Najeem asked for it (2026-12-21) to force-update after adding days. |
| **Favicon** | Chrome tab / home-screen icon: cream ع on a rounded dusk-over-dunes tile (site colours). `docs/favicon.svg` is the source; `docs/favicon.ico` (16/32/48), `favicon-32.png`, `icon-192.png`, `icon-512.png`, `apple-touch-icon.png` (square, 180 px) are rendered from it by `node scripts/make_icons.js`. `build.py` adds the `<link rel="icon">` tags + `theme-color` to the page head. | Najeem asked for it (2026-11-19). Change the SVG, then re-run the script. |
| Other | ☆ "I know this" stars, ✓ listened progress, light/dark theme (`alh-theme`), last day opened (`alh-last`). | localStorage keys all start `alh-`. |

---

## 3. Language rules (apply to site content AND to tutoring)

- **Gulf / UAE forms**, e.g. وِيَّاكْ wiyyāk (not مَعَكْ ma'ak), مُبْ mub, هْنِي hni, الْحِينْ al-heen, أَبَا abā / أَبْغَى, إِحْنَا ihna, إِنْتَ Inta, negate verbs with مَا (مَا أَحِبّْ, not لَا أَحِبّْ), يُومْ, -طَعَشْ numbers (إِحْدَعَشْ), ج pronounced y (يِيتْ) and ق as g where the Gulf does.
- If the lesson used a formal word, show the **Gulf word first and keep the lesson word visible**: as a colour-group alternative `[r:Gulf|lesson]`, or in the word row note, e.g. `["هْنِي", "here (Gulf; lesson هِنَا)"]`. The Gulf cleanup of Days 3–14 (PR #2, 2026-11-02) is the reference; its change list is in the project files `gulf-fixes/proposed-gulf-changes.md`.
- Commands use لَا, not مَا: لَا تْرُوحْ "don't go" (Gulf too). مَا negates statements (مَا أَحِبّْ).
- Before rewriting existing Arabic words in bulk, **send Najeem the list of proposed changes and wait for confirmation** (that's how the Gulf cleanup was done).
- **Every card**: full harakat on Arabic, `ten` (English-letter transliteration), `tta` (Tamil-script transliteration), `en`, `tm` (Tamil meaning), and a **required** `w` word-by-word list covering every word (small words too), with notes like "(Gulf)", "(to a woman)", "(ق = g)". `build.py` fails if `w` is missing.
- Interchangeable words: `[r:A|B]` red, `[b:A|B]` blue, `[g:A|B]` green. Same colour = same meaning, in `ar`, `ten`, `tta` and `w`.
- Follow the teacher's own Tamil transliteration style (e.g. மதா, ஹ்னி) and his English spellings where sensible.

### When acting as Najeem's tutor
- Use **only words and phrases from the lessons** in practice and quizzes, so the teacher doesn't think Najeem looked things up.
- Always show Arabic with harakat + transliteration + English (and Tamil where helpful).
- One phrase at a time with its word-by-word meaning, a quick quiz after each, a full revision at the end.
- A memory trick for each new word, preferably a Tamil or Hindi sound-alike.
- Activities: give the **Tamil** sentence, Najeem answers in Arabic, correct gently and show the right Gulf form.
- Voice practice: short replies, pause after each item, say "one, two, three" before a short Arabic word.
- When Najeem writes an Arabic word in chat they are learning, not switching language: reply in English with meaning, word-by-word, transliteration, Gulf usage, and say which day it comes from (search `data/days/`) or that it's new.
- When Najeem shares a new day's lesson: help them learn it, and add it to the site (section 4).

### Chat replies to Najeem
- Lead with the result, short and plain. Give the GitHub Pages link (with the hash, e.g. `#sheets`) when something changed on the site, and say deploys take a few minutes.
- Tech answers end with a `---` line, a bold "💡 Why this approach" heading, and 2–4 short `>` blockquote bullets.

---

## 4. Workflow: adding a new day (WhatsApp export)

Najeem uploads a **WhatsApp chat export `.zip`** (a `WhatsApp Chat with ….txt` plus the teacher's `AUD-YYYYMMDD-WA00NN.mp3` / `.opus` voice notes), or pastes the lesson text and attaches audio. Uploads in a Claude project land in `/mnt/project-files/uploads/hearth/<id>` with **no extension**; check with `file` and unzip into a fresh scratch folder (never into the repo; `raw/` and `*.zip` are git-ignored).

1. **Find the lesson.** Lessons start with a `*Day N*` header (emoji digits like `Day1️⃣7️⃣` too) from Riyas ALH. Ignore class reminders, Meet links, stickers, other members' messages and their voice notes. Only add days not already in `data/days/` (unless asked to redo one). Since Nov 2026 the export is often from Najeem's own group "Arabic temp", where Najeem forwards the teacher's messages: there the lesson lines are under Najeem's name, so take the `Day N` message and what follows it (skip "You deleted this message" lines). Day 2 had no text; Day 11 was a revision class (no file).
2. **Compress ("trim") the voice notes** to small mono MP3s:
   `scripts/compress_audio.sh path/to/AUD-*.mp3` → `docs/audio/<same name>.mp3` (mono, 22.05 kHz, 48 kbps). Keep the original WhatsApp file name; it's how notes are referenced everywhere.
3. **Write `data/days/dayNN.json`** (copy a recent day such as `day19.json`):
   ```
   { "day": 19, "icon": "question", "title": "Questions 2 · When? / Is…?", "arTitle": "…", "ta": "<Tamil title>",
     "keys": ["key phrases…"], "guide": {…}?, "activity": {"items": [{"ta": "<Tamil sentence>", "en": "…"}], "hint": "…"},
     "blocks": [ { "intro": ["AUD-…mp3"]?, "audio": ["AUD-…mp3", …], "split": [12, 11]?,
                   "sections": [ {"title": "1. When?", "ar": "مَتَى", "ta": "எப்போது?", "note"?, "grid"?,
                                  "items": [ {"ar","ten","tta","en","tm","w":[[ar,en],…],"tag"?,"key"?} ] } ] } ] }
   ```
   - One **block** = the text message(s) the teacher sent before a run of voice notes; `audio` lists those notes in chat order. `intro` = a note sent before any text of the day. A text message with no notes of its own joins the next block.
   - `icon` ∈ wave, people, pray, calendar, numbers, clock, hand, food, no, compass, question, book.
   - `grid: true` only for single-word vocabulary sections. `key: true` marks key phrases.
   - **Image posters** (`IMG-*.jpg` in the export): convert to `docs/pics/posters/dNN-k.webp` (720 px wide, WebP q80) and set `"poster"` on the section the poster belongs to (where it was sent in the chat).
   - `activity` comes from the day's `ACTIVITY DAY-N` list (Tamil sentences); add English and a `hint` with the lesson words to use.
4. **Teacher clips** ("Teacher says it"):
   ```bash
   pip install -r requirements.txt     # faster-whisper, numpy
   python3 scripts/transcribe.py       # data/transcripts/<note>.json, ~real time on 2 cores; run in background
   python3 scripts/make_icons.js    docs/favicon.svg -> PNG icons (Playwright); see the Favicon row in section 2
scripts/match.py            # updates data/clips.json and data splits
   ```
   `match.py` fuzzy-matches each phrase (and its Gulf/lesson variants) against the transcript, keeps teaching order, and fills gaps with approximate clips. It also cuts **word clips**: each word-by-word row is found, in order, among the transcript words inside the phrase clip (`word_clips()`); rows with no reliable match get no button.
   - **Hugging Face blocked?** (it often is from the cloud container). Get the same CTranslate2 Whisper *small* int8 model from npm, which is reachable: download the 4 tarballs `@skillninja/shortmovie-telop-model-p0`…`p3` (`curl` the `dist.tarball` URLs from registry.npmjs.org; don't `npm install`), untar into a scratch folder, `cat model.bin.part0..3 > small/model.bin`, copy the json files from p0, check `sha256sum` against `model.sha256`, then run `WHISPER_MODEL=/path/to/small python3 scripts/transcribe.py`. Worked 2026-11-19.
   - Whisper sometimes hears the teacher's Arabic as English. For phrases `match.py` misses, re-transcribe just that stretch (ffmpeg `-ss/-to`, `initial_prompt` = the phrase, `vad_filter=False`), trust only words with normal durations (a "word" lasting several seconds is the prompt echoing back), check speech with `silencedetect`, and put the hand-checked clip in `data/clips_manual.json` (`{day: {"block.sec.item": {f,s,e,r,w}}}`); `match.py` copies it over its own result; `null` there removes a clip the teacher never says (e.g. Day 31's poster words). If unsure, leave it out: no clip is better than a wrong one.
   - Note: re-running `match.py` from scratch changes a few old clips on Days 4, 7, 10 (the committed clips.json was made by an earlier version). On 2026-11-19 those old entries were kept as they were; only `"w"` was added where the phrase clip was unchanged.
4b. **Player text cues** (big-player "Teacher is explaining" card): `python3 scripts/cues.py N` lists the proposed cue for each phrase (from its clip; exact clips start 1 s early) with the transcript heard there, and drops phrases with no clip or out-of-order clips. Check each one, especially "≈" ones and stretches Whisper skipped: re-transcribe the stretch (ffmpeg `-ss/-to` to 16 kHz f32le → numpy, `initial_prompt` = the phrases, `vad_filter=False`; faster-whisper's own decoder fails with the installed `av`) and put corrections in `data/cues.json` under the day's `"fix": {note: [[t, "b.s.i"], …]}` (`[t, null]` removes the cue at t; `[null, "b.s.i"]` drops a phrase the teacher doesn't really go through). The quickest reliable check is a whole-note re-transcription in 25 s windows (`vad_filter=False`, `beam_size=1`, **no** prompt, `no_repeat_ngram_size=3`; a prompt makes Whisper echo the phrase list): the old clips are often off (Day 7's ordinals had matched the teens, 16th for 6th) and the teacher's order can differ from the lesson's. Then `python3 scripts/cues.py N --write` (keeps the fixes). A cue shows from t until the next one.
5. **WhatsApp text**: `python3 scripts/whatsapp_source.py "path/to/WhatsApp Chat with ….txt"` → `data/whatsapp.json`. **Careful:** it rewrites the whole file and empties days that are not in this export, so back the file up first and merge in only the new day (`indent=0`). Days 15–19 carry their WhatsApp text inline as `"wa"` on each item.
5b. **Verbs & nouns**: add the day's new verbs and nouns to `data/vocab.json` (section 5); existing words pick up the new day automatically.
5c. **Big-player text**: make and check the day's cues (step 4b).
6. **Build, check, push**: `python3 scripts/build.py` (also rewrites `docs/sw.js` + `docs/manifest.webmanifest` for offline use, so commit those too; prints phrases / voice notes per day and warns on missing audio, materials or transliteration), commit `data/ docs/` (and README/CLAUDE.md if counts or features changed: README says "Days 3–N are included"), push to `main`, check the Pages run.
7. **Reply** in 2–3 lines: days added, phrase and voice-note counts, how many phrases got a teacher clip, and anything skipped. Then offer to teach the new day (section 3).

---

## 5. Workflow: materials, videos, cheat sheets

- **Course PDFs** come from Najeem's Notion page "Arabic Class" (Najeem Home / Arabic Class) or uploads in the project. Put the PDF in `docs/materials/<kebab-name>.pdf` plus a first-page cover `<same-name>.jpg`, and add an entry to `data/materials.json`: `{file, thumb, day (number or null), date: "YYYY-MM-DD", kind?, title, ar, ta, by, pages}`. **`date` = the day it was shared** and is the sort key: live-class PDFs use the class date; day PDFs use the date of that day's voice notes (`AUD-YYYYMMDD`, latest one); PDFs Najeem shared without a known date use the date they arrived.
- **Training videos** (YouTube): `data/videos.json` entries `{id, day (or null), kind?, title, yt}`; `id` is the YouTube video id.
- **Scene pictures** (Gemini): `python3 scripts/pic_prompts.py` writes `data/pic_prompts.json`: one prompt per dialogue phrase (newest day first, `done` = picture exists) with the same STYLE + CAST + "no text" rule in every prompt, plus 2x2 `sheets` prompts (4 phrases per image) to stretch Gemini's daily image limit. Generate each image at gemini.google.com **signed in to Najeem's Google account** (Najeem asked for their own Chrome via Claude in Chrome; signed-out Gemini refuses images, and Claude must not sign in for them), download it, then `python3 scripts/add_pics.py IMG KEY [IMG KEY…]` or `add_pics.py --grid SHEET K1 K2 K3 K4` → 480×480 WebP (~30 KB) in `docs/pics/dNN-b-s-i.webp` + `data/pics.json` (`{day: {"b.s.i": file}}`). Re-run `pic_prompts.py`, then build. Look at each picture before adding it: skip any with text/letters in it or the wrong meaning. When a new day is added, its phrases show up in `pic_prompts.json` as not done.
- **Word pictures** (Gemini, 2026-12-08): one picture per verb / noun / describing word that shows the idea at a glance (tall = a tall man next to a short one, fast = a race car, verbs = someone doing the action), no text. Made in Najeem's own Chrome (Claude in Chrome, signed in to Gemini) as **2x2 sheets, 4 words per image** (prompt: "A square 2x2 grid of 4 cartoon panels for a children's picture dictionary, flat vector style, warm sand, teal and coral colours. Top-left: … No text or letters anywhere."; Gemini errored on a long prompt, the short one works; pick the Images tool). **Getting the image out**: Gemini shows it as a same-origin `blob:` `<img>`; with `javascript_tool` draw one panel onto a full-height fixed `<canvas>` overlay (no innerHTML: the page needs TrustedHTML), then `computer` `zoom` that region with `save_to_disk` and `scale: 0.55` (≈500 px); the PNG lands in the container's `/tmp/claude-tool-results/…`. Then `python3 scripts/add_word_pics.py PNG ARABIC [PNG ARABIC…]` (trims white/black borders → 400 px WebP ~12 KB in `docs/pics/words/<k>-<ten>.webp`, records `data/word_pics.json` `{headword ar: file}`); `build.py` adds `pic` to each vocab entry. Look at every panel first: skip any with text or the wrong meaning.
- **Verbs & nouns** (`data/vocab.json`): hand-written list `{k: "v"|"n"|"a", g: <topic group>, ar, ten, tta, en, tm, lesson?: {ar, ten}, forms?: [{ar, ten, en}] (verbs), more?: [{ar, ten}] (noun plurals / other forms), trick?, m?: [extra Arabic match forms, e.g. قَلْبَكْ for قَلْبْ]}`. `build.py` (`vocab()`) adds `d` (days it appears on, from the phrase Arabic and word-by-word rows, ignoring harakat and الـ), `ex` (first phrase with the word, preferring the headword) and `clip` (teacher's word clip from `clips.json` `"w"`), and **warns when a listed Arabic form is in no lesson** (never invent words; lesson words quoted in word-row notes count). When a new day is added, add its new verbs and nouns here (Gulf form first, Tamil meaning, a trick only when it's a real Tamil/Hindi sound-alike) and check the build shows no vocab warnings.
- **Cheat sheets / On the go**: `data/cheatsheets.json`, a list of sheets `{id, set: "cheat"|"go", group, title, ar, ta, day?, src: {file, pages, p}?, note?, cols: [{k, label, type: "ar"|"txt"|"ta", t?: <translit key>, under?: <col it folds under on phones>}], rows: [{…}]}`. Gulf form first with the slide's formal word alongside (e.g. إِحْنَا with نَحْنُ). Cheat sheets = grammar essentials copied from the trainers' slides only; everyday/practical tables go in On the go. When a new grammar PPT/PDF arrives, add it to materials **and** a sheet here.

---

## 6. File layout

```
CLAUDE.md                this file (keep it current)
README.md                human-facing overview, build and add-a-day steps
src/app.html             the whole app: CSS + JS; placeholders __DATA__, __MATERIALS__, __SHEETS__, __VOCAB__, __VIDEOS__, __BUILT__, __BUILT_ISO__
data/days/dayNN.json     lesson content, one file per day (Days 3–32 now; no 11, no 21 yet)
data/clips.json          per-phrase teacher clips {day: {items: {"block.sec.item": {f,s,e,r,approx?,w?}}, splits}} (match.py)
data/clips_manual.json   hand-checked clips that override match.py
data/transcripts/        whisper word timestamps per note (transcribe.py)
data/pics.json           scene pictures per phrase {day: {"b.s.i": "dNN-b-s-i.webp"}} (add_pics.py)
data/pic_prompts.json    Gemini prompts per dialogue phrase + 2x2 sheets (pic_prompts.py)
docs/pics/               scene pictures, 480 px WebP
docs/pics/posters/       teacher's image posters per day, 720 px WebP (section "poster")
data/cues.json           big-player text timings {day: {cues: {note: [[t, "b.s.i"]]}, fix?}} (scripts/cues.py + hand fixes)
data/whatsapp.json       original WhatsApp text per card (whatsapp_source.py)
data/materials.json      course PDFs list
data/videos.json         training videos list
data/cheatsheets.json    Cheat sheets + On the go tables
data/word_pics.json      Gemini picture per word {headword ar: file in docs/pics/words/} (add_word_pics.py)
data/vocab.json          Verbs & nouns page: every verb and noun from the lessons (build.py adds days, example, clip)
docs/index.html          BUILT site served by GitHub Pages (don't hand-edit)
docs/sw.js               BUILT offline service worker (from src/sw.js; don't hand-edit)
docs/manifest.webmanifest BUILT install manifest (build.py write_pwa())
src/sw.js                service worker template: __VERSION__, __SHELL__, __FILES__
docs/audio/              compressed voice notes (AUD-*.mp3)
docs/materials/          PDFs + .jpg covers
docs/favicon.svg + .ico/.png  site icons (source = the SVG; scripts/make_icons.js renders the rest)
docs/.nojekyll           keep (Pages serves files as-is)
dist/artifact.html       BUILT page body for the claude.ai artifact (git-ignored)
scripts/build.py         stitches everything into docs/index.html + dist/artifact.html
scripts/compress_audio.sh  WhatsApp notes -> mono 48 kbps MP3s in docs/audio/
scripts/transcribe.py    faster-whisper transcription with word timestamps
scripts/match.py         finds each phrase inside the notes -> data/clips.json
scripts/pic_prompts.py   writes the Gemini prompts -> data/pic_prompts.json
scripts/add_word_pics.py Gemini word picture(s) -> docs/pics/words/*.webp + data/word_pics.json
scripts/add_pics.py      Gemini image(s) -> docs/pics/*.webp + data/pics.json
scripts/cues.py          proposes/saves the big-player text cues for one day -> data/cues.json
scripts/whatsapp_source.py  links cards to the WhatsApp export -> data/whatsapp.json
```

Needs Python 3.10+ and `ffmpeg`/`ffprobe` (build.py reads note durations). Preview locally: `python3 -m http.server -d docs`, and check phone width (~390 px) as well as desktop, light and dark.

---

## 7. UI conventions

- Phone-first; the same layout on desktop. No horizontal scrolling; on phones secondary table columns fold under the main one (`under`).
- **Long text wraps, never spills or gets cut with "…"** (Najeem, 2026-12-21, Honor 400 Pro ≈ 412 px wide; also laptops). Use `flex-wrap`, `overflow-wrap:anywhere`, `<wbr>` after the "/" between alternatives; don't add `white-space:nowrap` + `text-overflow:ellipsis` to text (the mini player title is clamped to 2 lines). Before pushing a layout change, check every route at 412, 360, 320 and 1366/1920 px for elements past the screen edge (document `scrollWidth` must equal the viewport) and for ellipsis.
- CSS class names are global: the phrase picture rules are `figure.scene` because the hero's desert `<svg class="scene">` shares the name (a bare `.scene` rule shrank the hero picture to a 340 px box on laptops).
- Lists of things (cheat sheets, menu sections) start **collapsed**; offer Open all / Close all.
- Audio comes before the text it explains.
- Keep player controls big and simple (Najeem listens while driving).
- Arabic always with harakat and its transliteration next to it.
- Newest content first (days, materials sort default desc).
- New views get a hash route (`#settings`, `#offline`, `#tracker`, `#quiz`, `#materials`, `#sheets`, `#onthego`, `#words`, `#day-N`) and a side-menu entry.
- Store per-viewer settings in `localStorage` with an `alh-` prefix, wrapped so the page works without it.

---

## 8. Optional: the claude.ai artifact study page

Only when Najeem asks. `python3 scripts/build.py` writes `dist/artifact.html`; publish that file to https://claude.ai/artifact/RRVLCZktK9fatoRHQBgX67, sending only **new** audio as files `audio/<name>.mp3` and new PDFs/covers as `materials/<name>` (files already on the artifact stay). The page declares the `downloads` capability (plain `<a download>` does nothing in artifacts). Before publishing, compare the live page's days with your build so you don't drop a day another session added.

---

## 9. History of Najeem's requests (newest first)

- 2026-12-21: WhatsApp text box on each phrase card shows open by default; tap the WhatsApp text button to hide it. (Its CSS `display:flex` had been overriding `hidden`; `.wa-box[hidden]` rule added.)
- 2026-12-21: text no longer runs off the phone screen (Honor 400 Pro) or gets cut with "…": word-by-word hint, Verbs & nouns toggle, long "/" alternatives, menu and player titles now wrap. Laptop: the desert picture at the top was squeezed into a 340 px box on the left (a picture-card CSS rule hit it) and the closed side menu left a grey shadow strip on the left edge; both fixed.
- 2026-12-21: ⚙️ Settings page (`#settings`) with **Refresh the whole app** (force-update to get new days), Full reset, a "New lessons are out" bar, and the display toggles. Tested in Chromium: a simulated new deploy showed the bar, and Refresh loaded the new copy.
- 2026-12-21: mini player shows as soon as any audio plays, teacher clips and word clips too (shows "Loading…" until the clip starts). Fixed: on phones without the Wake Lock API the keep-awake video's `play` event stopped every teacher clip at once (the clip-stop listener now ignores non-audio elements).
- 2026-12-21: Days 31 (Let me · خَلِّينِي: 10 phrases + 5 poster words, 1 note) and 32 (I can / I can't · أَقْدَرْ / مَا أَقْدَرْ: 15 phrases, 2 notes). Teacher's image posters now show on their days (`"poster"` on a section, files in `docs/pics/posters/`). Teacher clips: all 10 Day 31 phrases (4 hand-checked, 1 ≈; the teacher doesn't read the poster words) and all 15 of Day 32 (6 hand-checked); 25 big-player cues. 18 new words on Verbs & nouns. Day 32 uses the site's أَقْدَرْ agdar spelling (the teacher writes Agdir; his text stays in WhatsApp text). The Hospital Conversations PDF in the export was already in Materials. Fixed: plain-text section notes (Days 25+) were showing as an empty box.
- 2026-12-15: installable app (PWA) + offline: every voice note, picture and PDF can be saved on the phone (`#offline`, ~103 MB in all: audio 67, PDFs 34, pictures 2); new days save by themselves after the first download. Tested in Chromium: after Download everything, the page, Day 30's voice note, word pictures and a PDF all loaded with the network off.
- 2026-12-09: Days 29 (Feelings · شُعُورْ: 21 feeling words + 8 sentences, 2 notes) and 30 (I want · أَبْغَى / أَبَا: 10 sentences, 1 note), all 39 phrases with a teacher clip (8 hand-checked in clips_manual.json) and 39 big-player cues (5 cue fixes). Day 29's notes run WA0016 (word list) then WA0015 (sentences), in chat order. 41 new words on Verbs & nouns (incl. 6 describing words). The lesson title says "I don't want" too, but no don't-want lines were shared yet. No PDFs in this export.
- 2026-12-08: Gemini pictures for words ("tall = a tall man, fast = a race car, sit / run / walk showing the action") and for hard-to-remember conversation phrases, made in Najeem's own Chrome. Describing words from Days 18 and 28 (32) added to the Words page as a third kind. Word pictures go in batches; see section 5 "Word pictures". Status end of 2026-12-08: all 32 describing words + 59 of 87 verbs have pictures (يِتْخَيَّلْ redone: the first try had a superhero logo letter); the 28 remaining verbs are تِسَكِّرْ (Do & happen) onward incl. the Blessings group, all nouns and the conversation scenes are still to do. Gemini stops at a daily image limit ("I can create more images as soon as your limit resets") after about 20 sheets; continue the next day.

- 2026-12-04: Day 28 (Adjectives · الصِّفَاتْ: 21 describing words + 7 sentences, 2 notes), 27 of 28 phrases with a teacher clip (2 hand-checked: ثَقِيلْ, عْيُوزْ), 27 big-player cues; جُوتِي and عِرْسْ added to Verbs & nouns (عَمَلْ under شُغُلْ). Live-class PDFs "Daily Routines" (1 Dec) and "Hospital Conversations" (3 Dec) in Materials; their Cheat sheet / On the go tables are still to do. Note 1 (WA0003) was dated 4 Dec but explains the word list, so it comes first.
- 2026-12-03: big player shows the WhatsApp text (+ harakat, transliteration, meaning) of the phrase the teacher is explaining, synced to the note. Najeem asked for it to be done day by day; cues were checked and pushed one day at a time; all of Days 3–27 are done (700 cues). For a new day, run section 4 step 4b. Some cues are best guesses where Whisper heard nothing (e.g. Day 17 family words); phrases the teacher never reads out (Day 7 teens and 35th–100th, Day 8 m/f colour table, Day 9 section 5) are dropped.
- 2026-12-01: Days 26 (Questions 3 · How many? / How far? · كَمْ, 17 phrases, 2 notes) and 27 (Questions 3 · Where? / How? · وِينْ / كَيْفْ, 21 phrases, 2 notes), with teacher clips + word clips (37 of 38; 10 hand-checked) and 16 new words on Verbs & nouns. Day 26's second note (WA0028) was sent after the activity, so it sits in the same block. The export's two PDFs were already in Materials.
- 2026-12-01: 🔤 Verbs & nouns page (`#words`): only the verbs (83) and nouns (245) from Days 3–25, Gulf form first, Tamil meaning, memory tricks, days, example phrase and teacher word clip; searchable.
- 2026-12-01: Activity tracker page (`#tracker`): tick, for each lesson day, listened / learned / said out loud / activity / quiz / revised; dates kept in the browser.
- 2026-11-25: Day 25 (They were · هُمْ كَانُوا / We were · إِحْنَا كِنَّا, 14 phrases, 2 notes, 13 teacher clips + word clips; 5 hand-checked in clips_manual.json); live-class PDF "Question Words in Spoken Arabic" (25 Nov) in Materials, with 1 Cheat sheet (Question words) and 2 On the go sheets (question examples).
- 2026-11-25: scene pictures for every dialogue phrase (characters acting it out, made with Gemini; tap to hear the teacher; 🖼️ on/off chip). Site wiring + prompts done; pictures still to generate (Gemini needs Najeem's Google sign-in; Claude in Chrome was not connected).
- 2026-11-24: Day 24 (She was · هِيَّ كَانَتْ, 13 phrases, 2 notes, teacher clips + word clips); live-class PDF "Polite Requests in Spoken Arabic" (23 Nov) in Materials, with 1 Cheat sheet (Polite request words) and 2 On the go sheets (polite request examples; sorry · one minute · wait).
- 2026-11-23: Day 23 (I was · أَنَا كِنْتْ); live-class PDF "Command & Prohibition Sentences" (19 Nov) in Materials, with 2 Cheat sheets (group Commands: do/don't for man · woman · all; do/don't/present/future) and 2 On the go sheets (everyday commands, everyday don'ts). Prohibitions keep لَا (لَا تْرُوحْ), as the Gulf does; the مَا rule is for statements.
- 2026-11-19: Materials: all PDFs listed by date (newest first), date shown on each; no "Course outline & reference" group.
- 2026-11-19: favicon for the Chrome tab (ع on a dusk tile) + apple-touch-icon.
- 2026-11-19: Day 22 (He was · هُوَّ كَانْ); audio clip for each word in "Word by word" (all days with transcripts); transcripts + clips for Days 16, 17, 20 using the Whisper model from npm.
- 2026-11-19: in-app volume booster for the quiet WhatsApp notes (default 3×, with limiter); quieter spoken "Day N" announcements.
- 2026-11-19: side menu lists the days first; Quiz, Materials and the sheets moved to the bottom.
- 2026-11-15: Day 20 (Possibility · مُمْكِنْ; Hugging Face blocked again, so no clips); "Last updated" stamp (UAE time) at the end of the side menu.
- 2026-11-11: this CLAUDE.md; keep it updated with every workflow/feature change.
- 2026-11-11: Cheat sheets = essentials laid out like the PPT; new On the go menu; numbers moved there; everything collapsible, collapsed by default.
- 2026-11-11: Cheat sheets from the PDF chart pages as tables; Days 18 (Adjectives) and 19 (Questions 2) added with 4 live-class PDFs (past, present & future, past continuous, meet a new person).
- 2026-11-10: mini player shows whenever audio plays; button = play/pause, title = open full player.
- 2026-11-10: days listed newest first. Rule: push everything directly to main; GitHub Pages is the page used.
- 2026-11-09: Materials (Notion PDFs + YouTube training videos, sortable, any order); audio before text; collapsible sections; driving-friendly player with repeat modes and distinct emoji.
- 2026-11-06: keep screen on while playing; headphone/car next/prev buttons.
- 2026-11-05: Day 17; ±5 s skip; full-screen player; prev/next note and day; spoken day and topic.
- 2026-11-04: WhatsApp-text button; Days 15–16.
- 2026-11-03: Audio only toggle; scroll progress bar.
- 2026-11-02: Gulf Arabic word fixes (confirmed list first); phone layout on desktop.
