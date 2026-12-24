# Millennial Sans

An OpenType font built on [Geist Sans](https://github.com/vercel/geist-font) that lowercases almost everything via `calt` (Contextual Alternates) while preserving names, places, and brands—powered by a quantized character n-gram classifier and positional prior compiled directly into OpenType `GSUB`.

Live playground & downloads: **[millenial-sans.5x5.studio](https://millenial-sans.5x5.studio)**

## How it works

Millennial Sans keeps your original capitalization intact in the DOM, file, and clipboard. When HarfBuzz, CoreText, or DirectWrite shapes text with `calt` enabled (on by default in browsers, macOS, and Figma), an 11-state finite-state machine inside `GSUB` scores every capitalized word:

1. **Proper-noun acronyms:** `AIM`, `NYC`, `LA`, `SF`, `USA`, `MTV`, `NASA` and similar acronyms are locked before the ALL CAPS sweep, so they stay in caps in normal prose (`left my away message on AIM`), unless they sit inside a shouting run (`OMG AIM IS DOWN`).
2. **ALL CAPS & camelCase sweep:** Shouting (`OMG PLEASE SEND IT ASAP`, `BRB MOM NEEDS THE PHONE LINE`), chat slang (`BRB`, `OMG`, `TTYL`) and `camelCase` lowercase cleanly.
3. **Core whitelist, contextual cues & places:** 252 high-frequency names/places/brands, 29 greeting and honorific cues (`Hi`, `Dear`, `Dr. Patel`), two-word places (`New York`, `Central Park`), initials (`I. M. Pei`), and `O'Brien` / `McDonald` forms are locked uppercase; standalone `I`/`I'm`, months, days, and 110 high-frequency English overrides are forced lowercase (unless preceded by a cue like `Hi May`).
4. **Source-casing positional prior:** Capitals typed mid-sentence after a lowercase word initialize to state `s8` (`we track bugs in Linear` keeps `Linear`); sentence-initial capitals and Title Case chains initialize to state `s3` (`Linear regression is cool.` drops to `linear`).
5. **420-feature quantized char-n-gram FST:** A sparse L1 logistic regression trained on W-NUT 17, Google 10k English words, NameDatabases world names, and US Census surnames is quantized to integer weights (`-3..+3`) and compiled into 16 `useExtension` lookups that step the leading capital's state glyph (`A.s0..Z.s10`) before a final threshold lookup (`s >= 6` stays uppercase).
6. **Geist `liga` compatibility:** All `calt` lookups sit at the front of `GSUB.LookupList` so Geist's `fi`/`fl`/`ff`/`tt` ligatures run afterward without breaking names like `Matthew`, `Sofia`, or `Seattle`.

## Weights & downloads

Compiled fonts live in `public/fonts/`:

- `MillennialSans-Regular.ttf` / `MillennialSans-Regular.woff2` (~110 KB)
- `MillennialSans-Bold.ttf` / `MillennialSans-Bold.woff2` (~111 KB)
- `MillennialSans-fonts.zip` (both weights + `OFL.txt`)

## Building the fonts

```bash
python3 -m pip install fonttools brotli uharfbuzz scikit-learn numpy

cd font
python3 compile_font.py
python3 verify_both.py
```

`font/model.json` holds the trained quantized weights from `font/train_model.py`. `font/compile_font.py` compiles Regular and Bold from Geist Sans TTFs, writes `MillennialSans-Regular` / `MillennialSans-Bold` (`.ttf` and `.woff2`) and `MillennialSans-fonts.zip`.

## Landing page

The site is a Next.js App Router app that loads Millennial Sans from `/fonts/` with `calt` enabled globally.

```bash
npm install
npm run dev
npm run build
```

Production is deployed on Vercel at [millenial-sans.5x5.studio](https://millenial-sans.5x5.studio).

## License

Millennial Sans is a modified version of **Geist Sans** by The Geist Project Authors ([vercel/geist-font](https://github.com/vercel/geist-font)).

The Font Software is licensed under the [SIL Open Font License, Version 1.1](font/OFL.txt). You may use, study, modify, and redistribute it under those terms. The fonts may not be sold by themselves. Documents set in Millennial Sans are not covered by the OFL.

Reserved Font Name: Geist. This derivative is named Millennial Sans.

Inspired by [@cyze_dev](https://x.com/cyze_dev/status/2136130620484993329).
