#!/usr/bin/env python3
"""Verify HarfBuzz shaping on BOTH Regular and Bold polished Millennial Sans builds."""
import json, os, sys
import uharfbuzz as hb
from fontTools.ttLib import TTFont

HERE = "/workspace/millennial-sans-ml"
REG_TTF = os.path.join(HERE, "dist_fonts", "MillennialSans-Regular.ttf")
BOLD_TTF = os.path.join(HERE, "dist_fonts", "MillennialSans-Bold.ttf")
MODEL = json.load(open(os.path.join(HERE, "model.json")))

class Shaper:
    def __init__(self, ttf_path):
        self.tt = TTFont(ttf_path)
        self.gorder = self.tt.getGlyphOrder()
        cmap = self.tt.getBestCmap()
        self.g2c = {}
        for cp, gn in cmap.items():
            if gn not in self.g2c:
                self.g2c[gn] = chr(cp)
        for gn in self.gorder:
            if gn.endswith(".liga"):
                parts = gn[:-5].split("_")
                if all(len(p) == 1 and p.isalpha() for p in parts):
                    self.g2c[gn] = "".join(parts)
        self.g2c.update({"fi": "fi", "fl": "fl", "f_f": "ff", "f_i": "fi", "f_l": "fl",
                         "f_f_i": "ffi", "f_f_l": "ffl", "t_t": "tt", "f_t": "ft"})
        blob = hb.Blob.from_file_path(ttf_path)
        self.font = hb.Font(hb.Face(blob))

    def shape(self, text):
        buf = hb.Buffer()
        buf.add_str(text)
        buf.guess_segment_properties()
        hb.shape(self.font, buf, {"calt": True, "liga": True})
        return "".join(self.g2c.get(self.gorder[i.codepoint], f"[{self.gorder[i.codepoint]}]") for i in buf.glyph_infos)

reg = Shaper(REG_TTF)
bold = Shaper(BOLD_TTF)

# Check name table has zero v1/v2/ML mentions
for label, sh in [("Regular", reg), ("Bold", bold)]:
    for rec in sh.tt["name"].names:
        s = rec.toUnicode()
        if any(bad in s.lower() for bad in ["millennial sans ml", "experimental", " v1", " v2", "v2-ml"]):
            print(f"BAD NAME RECORD in {label}: id={rec.nameID} -> {s}")
            sys.exit(1)
print("Name table check PASSED (zero v1/v2/ML/experimental mentions).")

v1_wl = set()
for line in open("/workspace/millennial-sans/names_raw.txt"):
    line = line.strip()
    if not line or line.startswith("#"): continue
    for w in line.split():
        if w.isascii() and w.isalpha() and len(w) > 1 and w[0].isupper() and w[1:].islower():
            v1_wl.add(w.lower())

truly_unseen = [w for w in MODEL["heldout"]["unseen_names"] if w not in v1_wl]

suites = {
    "unseen_world_names_sent_init": [(f"{w.capitalize()} joined the call.", f"{w.capitalize()} joined the call.") for w in truly_unseen],
    "unseen_world_names_mid_sent": [(f"ping {w.capitalize()} on slack", f"ping {w.capitalize()} on slack") for w in truly_unseen],
    "prompt_surnames_sent_init": [(f"{w.capitalize()} emailed me.", f"{w.capitalize()} emailed me.") for w in MODEL["heldout"]["prompt_surnames"]],
    "prompt_brands_mid_sent": [
        ("we track bugs in Linear", "we track bugs in Linear"),
        ("we code in Cursor", "we code in Cursor"),
        ("wrote it in Notion", "wrote it in Notion"),
        ("designed in Figma", "designed in Figma"),
        ("open it in Raycast", "open it in Raycast"),
        ("deployed on Vercel", "deployed on Vercel"),
        ("billed via Stripe", "billed via Stripe"),
        ("stored in Supabase", "stored in Supabase"),
        ("published on Substack", "published on Substack"),
    ],
    "brands_sent_init_ordinary": [
        ("Linear regression is cool.", "linear regression is cool."),
        ("Cursor blinked on screen.", "cursor blinked on screen."),
        ("Notion of time faded.", "notion of time faded."),
        ("Stripe pattern looks great.", "stripe pattern looks great."),
        ("Raycast hit the wall.", "raycast hit the wall."),
        ("Ramp leads to the door.", "ramp leads to the door."),
        ("Mercury is rising fast.", "mercury is rising fast."),
        ("Loom sat in the corner.", "loom sat in the corner."),
        ("Clerk handed the receipt.", "clerk handed the receipt."),
        ("Resend the email please.", "resend the email please."),
    ],
    "unseen_brands_mid_sent": [(f"we use {w.capitalize()} daily", f"we use {w.capitalize()} daily") for w in MODEL["heldout"]["unseen_brands"]],
    "ordinary_words_sent_init": [(f"{w.capitalize()} works fine.", f"{w.lower()} works fine.") for w in MODEL["heldout"]["ordinary_words"]],
    "core_rules": [
        ("I think I'm ready", "i think i'm ready"),
        ("I'll go and I've got it", "i'll go and i've got it"),
        ("see you in May on Monday", "see you in may on monday"),
        ("Hi May", "hi May"),
        ("I Literally Cannot Believe This Happened", "i literally cannot believe this happened"),
        ("The Quick Brown Fox Jumped Over The Lazy Dog", "the quick brown fox jumped over the lazy dog"),
        ("OMG PLEASE SEND IT ASAP", "omg please send it asap"),
        ("Dr Patel lives in New York", "Dr Patel lives in New York"),
        ("Dr. Patel lives in New York's east village", "Dr. Patel lives in New York's east village"),
        ("O'Brien met McDonald in Seattle", "O'Brien met McDonald in Seattle"),
        ("Hi Team, please ping Zoltan", "hi team, please ping Zoltan"),
        ("camelCase and iPhone both lowercase", "camelcase and iphone both lowercase"),
        ("Hi Maya, Did Priya See The Venmo Request?", "hi Maya, did Priya see the Venmo request?"),
        ("Grabbed Trader Joe's Snacks In Seattle", "grabbed Trader Joe's snacks in Seattle"),
    ],
}

mismatches = 0
for name, cases in suites.items():
    r_ok = 0
    b_ok = 0
    for inp, exp in cases:
        ro = reg.shape(inp)
        bo = bold.shape(inp)
        if ro != bo:
            mismatches += 1
            print(f"REG/BOLD MISMATCH on {inp}: reg={ro} bold={bo}")
        r_ok += int(ro == exp)
        b_ok += int(bo == exp)
        if name == "core_rules" and ro != exp:
            print(f"  CORE FAIL: {inp} -> {ro} (exp: {exp})")
    n = len(cases)
    print(f"  {name:32s}: Regular={r_ok:2d}/{n:2d} ({100*r_ok/n:5.1f}%) | Bold={b_ok:2d}/{n:2d} ({100*b_ok/n:5.1f}%)")
print(f"Regular vs Bold shaping mismatches: {mismatches}")

print("\n--- Extra landing-page copy checks ---")
for s in [
    "Millennial Sans",
    "Type Like The Group Chat. The Font Quietly Drops The Capitals, Except On Names, Places And Brands.",
    "Grabbed snacks.",
    "Grabbed Trader Joe's Snacks In Seattle",
    "Hi Maya, Did Priya See The Venmo Request?",
]:
    print(" ", s, "=>", reg.shape(s))
for w in MODEL["heldout"]["ordinary_words"]:
    o = reg.shape(w.capitalize() + " works fine.")
    if o != w + " works fine.":
        print("  REMAINING ORD FP:", w, "->", o)
