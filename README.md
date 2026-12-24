# Millennial Sans

Millennial Sans is an OpenType font that **lowercases most things, but keeps names capitalized**.

You type like the group chat: oat milk matcha plans, a Venmo request, “per my last email,” or a last-minute cancel to stay in. The font draws most capitals as lowercase letters, and leaves names, places, brands, honorifics, and initials standing. The characters in the file never change — only the glyphs do.

This repository contains the compiled fonts, the landing page, and the source used to rebuild Millennial Sans from [Geist Sans](https://github.com/vercel/geist-font).

Live specimen: [https://millenial-sans.5x5.studio](https://millenial-sans.5x5.studio)

## How it works

Millennial Sans is Geist Sans plus a `calt` (contextual alternates) feature in the OpenType `GSUB` table. Lookups run in this order:

1. **ALL CAPS** — an uppercase letter that touches another uppercase letter is drawn lowercase, including possessives like `SARAH'S`.
2. **Cue exceptions** — after `Hi` / `Hey` / `Thanks` / `Dear` / `From`, ordinary words such as `Team`, `Guys`, and `Everyone` still lowercase.
3. **Shadow words** — ordinary words that begin with a protected name (`Literally` ← `Li`, `Tomorrow` ← `Tom`, `Sample` ← `Sam`) are forced lowercase so the dictionary cannot save them.
4. **Start-of-text locks** — a capital right after a cue at the very beginning of the text is swapped for a locked copy so later rules cannot erase it.
5. **Main pass**
   - keep a capital after one of **31 contextual cues** (`hi Maya`, `dear April`, `Dr. Patel`, `from Cursor`, …)
   - keep honorifics when they are followed by a Title-case name
   - keep both words of two-word places (`New York`, `San Francisco`, `Long Island`) via lookahead / lookbehind
   - keep **1,217** curated Title-case names, places, and brands
   - keep apostrophe and Mc/Mac surnames (`O'Brien`, `McDonald`, `MacArthur`)
   - keep initials (`I. M. Pei`, `F. Scott Fitzgerald`, `E.B. White`)
   - lowercase leftover capitals, including camelCase leftovers
6. **Unlock** — locked capitals are restored to normal capital glyphs.

The dictionary is large enough to overflow 16-bit lookup offsets, so every Millennial lookup uses 32-bit Extension (`useExtension`) positioning. Geist’s `liga` feature (`fi` / `fl` / `ff` / `tt`) is preserved; `calt` lookups are moved to the front of the lookup list so sequences like `Matthew`, `Benefit`, and `Scott` are not broken by ligatures.

`font/test_shaping.py` shapes **182** sentences with HarfBuzz and checks the result.

### Honest limits

- ALL CAPS names and acronyms (`MAYA`, `NYC`, `SF`) lowercase with the rest of the shout.
- Unlisted names lowercase unless a cue (`Hi Devon`) or another rule protects them.
- Accented capitals stay as typed.
- Ambiguous name-words that are also ordinary English (`May`, `Will`, `Mark`, months, days) stay lowercase unless a cue is present: `in May` → `in may`, `Hi May` → `hi May`.

## Download

Grab the zip from the site, or use the files in [`public/fonts/`](public/fonts/):

| File | Use |
| --- | --- |
| [`MillennialSans-fonts.zip`](public/fonts/MillennialSans-fonts.zip) | Regular + Bold `.ttf` / `.woff2` and `OFL.txt` |
| [`MillennialSans-Regular.ttf`](public/fonts/MillennialSans-Regular.ttf) | Desktop Regular |
| [`MillennialSans-Bold.ttf`](public/fonts/MillennialSans-Bold.ttf) | Desktop Bold |
| [`MillennialSans-Regular.woff2`](public/fonts/MillennialSans-Regular.woff2) | Web Regular |
| [`MillennialSans-Bold.woff2`](public/fonts/MillennialSans-Bold.woff2) | Web Bold |
| [`OFL.txt`](public/fonts/OFL.txt) | SIL Open Font License 1.1 |

### CSS

```css
@font-face {
  font-family: "Millennial Sans";
  src: url("MillennialSans-Regular.woff2") format("woff2");
  font-weight: 400;
  font-style: normal;
  font-display: swap;
}

@font-face {
  font-family: "Millennial Sans";
  src: url("MillennialSans-Bold.woff2") format("woff2");
  font-weight: 700;
  font-style: normal;
  font-display: swap;
}

body {
  font-family: "Millennial Sans", sans-serif;
  font-feature-settings: "calt" 1;
  font-variant-ligatures: contextual;
}
```

Turn the effect off with `font-feature-settings: "calt" 0`.

### Desktop

- **macOS:** open the `.ttf` files in Font Book and install.
- **Windows:** right-click each `.ttf` and choose Install.
- **Figma:** install the fonts locally, restart Figma, and enable contextual alternates if a text style has `calt` turned off.

## Rebuild and test

The build expects Geist Sans TrueType files and Python packages `fonttools` and `brotli`. Tests also need `uharfbuzz`.

```bash
# from the repo root
git clone --depth 1 https://github.com/vercel/geist-font font/geist/geist-font

python3 -m pip install fonttools brotli uharfbuzz

cd font
python3 build_font.py
python3 test_shaping.py Regular
python3 test_shaping.py Bold
```

`build_font.py` reads `names_raw.txt`, writes `MillennialSans-Regular.ttf` / `MillennialSans-Bold.ttf` (and matching `.woff2` files) into `font/`, and regenerates `shadow_words.txt`. Copy the compiled files into `public/fonts/` and refresh `MillennialSans-fonts.zip` when you ship a new build.

`names_raw.txt` is the source dictionary. Words that are also ordinary English, months, or days are listed as `AMBIGUOUS` in `build_font.py` and are protected only after a cue.

## Landing page

The site is a Next.js App Router app. It loads Millennial Sans from `/fonts/` and turns `calt` on globally. The playground is prefilled with group-chat copy so you can poke at names, places, Venmo requests, and ALL CAPS energy.

```bash
npm install
npm run dev
```

```bash
npm run build
```

Vercel detects Next.js with zero extra config. Production is [millenial-sans.5x5.studio](https://millenial-sans.5x5.studio).

## License

Millennial Sans is a modified version of **Geist Sans** by The Geist Project Authors ([vercel/geist-font](https://github.com/vercel/geist-font)).

The Font Software is licensed under the [SIL Open Font License, Version 1.1](font/OFL.txt). You may use, study, modify, and redistribute it under those terms. The fonts may not be sold by themselves. Documents set in Millennial Sans are not covered by the OFL.

Reserved Font Name: Geist. This derivative is named Millennial Sans.

Inspired by [@cyze_dev](https://x.com/cyze_dev/status/2136130620484993329).
