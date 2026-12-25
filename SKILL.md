---
name: talk-reel-pro
description: Use when turning a green-screen talking-head video (ustaz lecture, speech, Cham/Khmer/Arabic) into a professional TikTok/Reels edit with cut-out speaker, kinetic Khmer text, 3D props, verse cards and a designed cover.
---

# Talk Reel Pro (កាត់វីដេអូនិយាយ បែបអាជីព + Cover)

Turns one long green-screen talk into a 1080x1920, 30 fps edit: the speaker cut out on cream/green/dark scenes, big Khmer keywords landing on the spoken word, 3D props, chapter cards, Quran/hadith cards lit word by word, end card, and a designed cover. No music; only soft whooshes.

Reply to the user in Khmer.

## User preferences (keep)
- Speaker in **natural colour**, never black and white.
- **Full talk** by default: shorten only silences. Make a short clip only if asked.
- Soft green #55b26c is the main colour. Khmer text is Kantumruy Pro, Arabic is Amiri.
- Speaker's name in the header, on the name tag at the greeting, and on the end card. Ask for the name if unknown; never guess who someone is.
- End credit: រៀបចំដោយ ស្លៃម៉ាន · TikTok: Lemon · FB: Abu Mannan.
- Always deliver a designed **cover** with the video.
- Formal, smooth Khmer: ព្យាការី ﷺ មានប្រសាសន៍ថា · អល់ឡោះ ជាម្ចាស់ដ៏ខ្ពង់ខ្ពស់ មានបន្ទូលថា · បួស · ស៊ុណ្ណះ.

## Files
- `scripts/setup.sh`, `get_models.sh`: working folder, fonts, three.js, speech models.
- `scripts/transcribe.py`, `keep.py`, `key.py`, `props.py`, `need.py`, `preview.py`, `render.py`, `audio.py`, `finish.sh`, `cover.py`.
- `assets/engine.html` draws every scene; `assets/props.html` renders the 3D props.
- `examples/scenes-10-days.js`: a complete finished 6-minute scene plan. Copy its structure and replace the content.

## Workflow (use a task list)
Skill files are read-only: work in a new folder.

1. **Setup:** `bash <skill>/scripts/setup.sh SRC.mp4 WORK && cd WORK && bash get_models.sh`, then keep a server running in WORK: `(setsid nohup python3 -m http.server 8123 >/dev/null 2>&1 &)`. The server must run in WORK for every later step. Look at a contact sheet of the source.
2. **Transcribe:** `python3 transcribe.py > full.txt`. Two models, short phrases, a time on every word.
   - Neither model is told the language. Cham often comes out in Latin letters. Cham words seen: haploh = 10, hagai/harei = day, awal bulan = start of month, haton/thun = year, siam jieng = better than, kayua = because, tidua/tiklau/tipak/tilimeu = 2nd to 5th, sumpah = swear, ampun = forgive, duis/tusa = sin, aek/a = fast, phala = reward, malaikat = angels, halun = servant, apuei naraka = hellfire, ngap haji = perform hajj.
   - Read both versions of each phrase, find the structure (question, numbered points, conclusion), and write a plain Khmer meaning for each phrase. If a phrase stays unclear, keep the text general and list its time for the user to check.
3. **Verify religion:** search the web for every ayah and hadith (exact wording, book, number). Show the wording the speaker recites. Say in the reply that you added the numbers, and flag any scholarly question. Never put an unverified number on screen.
4. **Pauses:** `python3 keep.py END_SECOND` (last second of speech). Writes `keep.json`; silences over 0.7 s are shortened.
5. **Scenes:** write `scenes.js` (schema below), then `python3 need.py`. It prints errors, total frames and scene starts, and writes `need.json` and `info.json`. Run it again after **every** change of scene times, before keying, audio or rendering.
6. **Cut-out:** `python3 key.py test`, look at `spc/t*.webp` over cream and green. Then run both in the background: `key.py run 0` and `key.py run 1` (about 7 min for 6,000 frames).
   - `project.json` `crop` = [x0,y0,x1,y1] around the speaker. If the crop size changes, set `SP` in scenes.js: w,h = crop size x 1.6; cx = face centre x on the sprite; cut = sprite pixels shown (hide table or flowers).
   - The key uses (green - red)/green, so it needs a green backdrop. For another background, make a person matte first (see cmc-video-effects).
7. **Props:** `python3 props.py test NAME`, look, then `python3 props.py full` (only names listed in `N`). Frame count = longest screen time x 30.
8. **Preview:** `python3 preview.py all` gives one still per text group. Tile them with montage and look at every one: overlap with the card or the head, subscripts, spelling, name tag clear of the mouth, missing props.
9. **Render:** run `render.py 0` and `render.py 1` in the background (6 min of video = about 25 min). Segments go to `full/`. After a fix, re-render only the changed ones: `render.py PARITY SEGMENT_NUMBER...` (parity = segment number mod 2). If scene times changed, segment borders move too: render all again.
10. **Join:** `bash finish.sh OUT.mp4 [bitrate]`. 3900k gives about 31 MB per minute; use 2500k if the phone or app needs a smaller file.
11. **Cover:** see below.
12. **Check:** frames across the whole file, voice against the source (offset under 40 ms), no black gaps. Send the video and cover with SendUserFile.
13. **Reply (Khmer, short):** what was made, and a numbered list of times where the translation should be checked by someone who understands the speech.

Never run rm with wildcards in the working folder: write new output over old, or use a new folder.

## scenes.js
All times are **source seconds**; the engine maps them through keep.json.

Constants: `NAME`, `HEAD` (header right before chapter 1), `CHAP` + `CHN` (chapter label and count), `SP`, `END` {kicker,title,items[],cta,credit}, `COVER[]`, `N` {prop: frames}, `C` (scenes), `CH` [[time, header label]].

Scene: `{s:start, k:kind, tr:transition, ...}`. tr = whip / up / zoom / circle, or none for a cut.

| k | shows | fields |
|---|---|---|
| sp | speaker + text | bg cream/green/dark, z zoom, x shift, gh ghost word, tag:1 name tag, g |
| card | square 3D prop on cream | o prop, gh, g |
| full | full-screen prop | o, src, g |
| verse | Arabic word by word + Khmer | pre [t,text], ar [[ [t,word],... ] per line], km [lines], kt time, src |
| chap | giant chapter number | n Khmer digit |
| num | giant counter + ticks | g, n [[t,digit,label]] |
| list | checklist ticked on the word | title [t,text], it [[t,text]], foot [t,text] |
| end | recap card, about 7 s | last scene, s = last keep time + 0.01 |

`g` = text groups, each replacing the last: `[start, [style,[t,'chunk'],...], ...]`. Styles: t thin, m medium, b bold keyword, a Arabic. Two or three lines per group, one bold keyword.

Props: ten, blocks, book, tasbih, lantern, scale, globe, cal (day 9), cal10, mount (Arafah), glass (hourglasses), dates, fire, sky. Add one with `S.name=()=>...` in props.html returning `{s,c,f}`; f(p) runs p from 0 to 1. Keep white/grey + green. No faces, no prophets, no angels.

Rhythm: a new picture every 3-8 s, never the same background twice in a row, speaker visible in about 60% of the time, chapter card on each numbered point, hook question in the first 3 s.

## Cover
Fill `COVER` in scenes.js, then `python3 cover.py`. It writes `cover-1.jpg`, `cover-2.jpg`... (1080x1920) and `cover-grid.jpg`, the centre 3:4 crop. Look at both.

`{bg:'green'|'cream', lines:[['ហេតុអ្វី'],['១០ ថ្ងៃនេះ',true],['ប្រសើរជាងគេ?']], hl:box colour, hlText, ghost:'عشر', frame, x, z, kicker, foot}`
- Title: 2-3 short lines, one highlighted (`true`). A question or a surprising promise that the talk really answers.
- `kicker` is the top pill (default: speaker's name). `foot` is the bottom pill (topic).
- `frame`: number of a file in `spc/` with eyes open and mouth closed. Use `x` to centre the face, and lower `z` if the hat touches the title.
- Keep the title and face between y 240 and 1680, so the profile grid does not crop them.
- Make two versions (green with a yellow box, cream with a green box) and let the user choose.
