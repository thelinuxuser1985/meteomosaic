# Translating Moldova Weather

The widget ships with English and Russian. Any other language is one JSON file.

1. Copy `plasmoid/contents/lang/en.json` to `<code>.json` — a two- or three-letter language code: `pl.json`, `it.json`.
   Already have a draft? `drafts/` holds machine translations (uk = `ua.json`, be, ro, de, es, fr, pt, tr, ar, zh = `cn.json`)
   that nobody has checked yet: start from one of them and correct it.
2. Translate the values. Do not change the keys (left side) and keep `{n}`, `{city}`-like placeholders.
   The `_help` block explains where each text appears; delete it from your file. Labels should stay short.
   Plain text only: no HTML, no line breaks.
   Fill in `name`, `locale` (e.g. `pl_PL`), `decimal` (`.` or `,`), `rtl`, `wind_dirs`.
3. Check the file: `moldova-weather --check-lang pl.json` (or `python3 plasmoid/contents/code/run.py --check-lang pl.json`).
4. Try it: put the file into `~/.local/share/moldova-weather/lang/`, log out and in (or restart Plasma), then choose the language
   in the widget settings. Anything missing is shown in English.
5. Send the file as an issue or a pull request. Checked languages are added to the widget in the next release, with credit.

If rp5 has no pages in your language, place names come from its English pages, and the weather descriptions from your file.

For maintainers: a checked language goes to `plasmoid/contents/lang/`, then run `python3 -I tools/build_langs.py`
(it also verifies keys and placeholders). `review_*.md` are tables made from the drafts by `tools/gen_review.py`.
