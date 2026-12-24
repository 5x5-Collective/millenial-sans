#!/usr/bin/env python3
"""Build Millennial Sans from OFL Geist Sans.

Millennial Sans lowercases (almost) every capital letter via an OpenType 'calt'
contextual-alternate feature, except names, which keep their capital.

Pipeline (lookup order matters):
  1. mill_allcaps : an uppercase letter that touches another uppercase letter
                    (ALL CAPS words, incl. SARAH'S) -> lowercase.
  2. mill_cue_exc : Title-case non-name words right after Hi/Hey/Thanks/Dear/From
                    (Everyone, Team, Guys, ...) -> lowercase first letter.
  3. mill_main    : (a) uppercase preceded by a lowercase letter (camelCase,
                        iPhone, SARAH's after step 1) -> lowercase
                    (b) ignore: name cues ("hi X", "dear X", "mr. X", "from X"...)
                    (c) ignore: curated dictionary of Title-case names / places / brands
                    (d) every remaining uppercase letter -> lowercase
All lookups use extension positioning (useExtension) so large lookups never
hit 16-bit offset limits.
"""
import os, re, sys, json
from fontTools.ttLib import TTFont
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "geist", "geist-font", "Geist", "ttf")
UPPER = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
LOWER = UPPER.lower()

# Glyphs that can precede a cue word without being part of it (word boundary).
BOUNDARY_GLYPHS = ["space", "comma", "period", "exclam", "question", "colon", "semicolon",
                   "parenleft", "bracketleft", "braceleft", "quotedbl", "quotesingle",
                   "quotedblleft", "quoteleft", "hyphen", "endash", "emdash", "slash",
                   "asterisk", "underscore",
                   # real-world Unicode punctuation
                   "quoteright", "quotedblright", "ellipsis", "parenright", "bracketright",
                   "braceright", "backslash", "guillemotleft", "guillemotright",
                   "guilsinglleft", "guilsinglright", "uni00A0", "bullet", "bar", "at",
                   "numbersign"]

# ---------------------------------------------------------------- dictionary
def load_names():
    names, seen = [], set()
    for line in open(os.path.join(HERE, "names_raw.txt"), encoding="utf-8"):
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        for w in line.split():
            if w.isascii() and w.isalpha() and len(w) > 1 and w[0].isupper() and w[1:].islower():
                if w not in seen:
                    seen.add(w); names.append(w)
    return names

# Names that are also ordinary English words (or months / days) -> NOT protected
# by the dictionary; they are only kept capital after a name cue like "hi Will".
AMBIGUOUS = set("""May Will Mark Bill Art Grace Hope Joy Chase Grant Page Rose Summer Winter
April June August March Jan Dawn Faith Holly Ivy Iris Laurel Olive Hazel Fern Sky Star
 Melody Honey Frank Guy Miles Penny Randy Rich 
King Hill Green Wood Young Long Bell Price West Lane Dean Ray Stone Fox Rice Hart Black
White Brown Gray Grey Park Day Best Moon Love Sun Ford Swift Rust  
Baker Carpenter Fisher Gardner   Cooper Turner Bishop Marshall Reed Clay Banks
Fields Flowers Rivers Snow Frost Sharp Strong Smart Noble Savage Moody Wise Rich Good Little
Short Powers Land English French German China Turkey Chile Jersey
  Houston  Jefferson Franklin Cleveland  Columbus
Savannah  Christian Prince Duke Earl Baron
Van Von De La Le Di Da Del Della St Saint Mc Mac
New Can The For And Not Are Was All One Out Get Has Him His How Man Now Old
See Two Way Who Did Let Put Say She Too Use Her Its Our Per Set Try Why Yes Yet You
Wade Bud Chip Dusty Skip Rocky Bear Ace Red Mack Tex Poland Drew Glen Gene Merry Angel Cliff
Berry Cook Woods Richmond Bush Dick Harry Peter Glenn Island
""".split())
# keep some that are overwhelmingly names in chat usage? none -- cues cover them.

# Extra ordinary words (sentence case) that must never be protected even if they
# sneak into the names list.
def load_words():
    words = set()
    p = os.path.join(HERE, "words.txt")
    if os.path.exists(p):
        words |= {w.strip().lower() for w in open(p) if w.strip()}
    return words

# ----------------------------------------------------------- cue definitions
# (tokens, case-insensitive on first letter because it may already be lowercase)
CUES = [
    ["H", "i"], ["H", "e", "y"], ["D", "e", "a", "r"],
    ["M", "r", "."], ["M", "s", "."], ["M", "r", "s", "."], ["D", "r", "."],
    ["M", "e", "e", "t"], ["F", "r", "o", "m"], ["T", "h", "a", "n", "k", "s"],
    ["H", "e", "l", "l", "o"],
    ["D", "r"], ["M", "r"], ["M", "s"], ["M", "r", "s"], ["P", "r", "o", "f"], ["P", "r", "o", "f", "."],
    ["A", "u", "n", "t"], ["U", "n", "c", "l", "e"], ["C", "o", "u", "s", "i", "n"], ["C", "o", "a", "c", "h"],
    ["S", "e", "n", "."], ["S", "e", "n"], ["R", "e", "p", "."], ["R", "e", "p"],
    ["G", "o", "v", "."], ["G", "o", "v"], ["P", "r", "e", "s", "."], ["P", "r", "e", "s"],
    ["R", "e", "v", "."], ["R", "e", "v"],
]
CUE_EXCEPTIONS = """Everyone Everybody Guys Guy All Team There Folks Folks Yall Both Again Friend Friends
People Sir Madam Maam Mate Bud Pal Dude Bro Sis Best Babe Love Honey You Your
Fam Squad Crew Gang World Chat Ladies Gentlemen Sir Madam Man Girl Boy Dear
For The And But So You Your My Our His Her Their This That These Those A An In On At To Of
Is It Its All Any Some Very Just Not No Yes If We Us Me I Let Please Sorry Sure Ok Okay
Sure Please Thanks Thank Welcome Good Morning Afternoon Evening Night Luck
Now Then Soon Later Today Tomorrow Yesterday Here This That It Me My""".split()

def g(ch):
    return {".": "period", " ": "space", "'": "quotesingle", "-": "hyphen"}.get(ch, ch)

def variants(tok, first):
    if first and tok.isalpha():
        return "[%s %s %s.mill]" % (tok.upper(), tok.lower(), tok.upper())
    return g(tok.lower() if tok.isalpha() and not first else tok)

def cue_backtrack(cue):
    """Backtrack text for 'cue' + space. feaLib writes backtrack in text order and
    reverses it into GSUB itself. Returns the variant that requires a word boundary
    before the cue, so 'Sushi Was' / 'Delhi Last' do not count as the cue 'hi'."""
    parts = [variants(t, i == 0) for i, t in enumerate(cue)] + ["space"]
    return " ".join(["@BOUND"] + parts)

def cue_backtrack_bare(cue):
    parts = [variants(t, i == 0) for i, t in enumerate(cue)] + ["space"]
    return " ".join(parts)

def word_seq(word):
    """Title-case word -> 'X' lower lower ... ; returns (first upper, rest)."""
    return word[0].upper(), [c.lower() for c in word[1:]]

# Ordinary words that may be missing from the frequency list, plus contractions.
EXTRA_WORDS = """done don don't dont donut donate donation donkey
same sample samples sampled sampling samosa
dance dancer dancing danger dangerous
tomorrow tomato tomb tombstone
benefit benefits benefactor beneath bench bend bent
maximum maximize
path paths pattern patterns patio patience patient patrol patriot
robot robots robust robe
suede sued
please pleasant pleasure
literally literal literature literary little live lives life like likes
line lines link links list lists listen liberty library liquor
""".split()

# ------------------------------------------------ honorifics + multi-word places
# Honorifics: kept capitalized only when followed by " " or ". " and a Title-case word.
HONORIFICS = ["Dr", "Mr", "Ms", "Mrs", "Prof", "Sen", "Rep", "Gov", "Pres", "Rev",
              "Aunt", "Uncle", "Cousin", "Coach"]

# Two-word proper places. Each entry: (first word, optional '.', second word).
PLACES = [
    ("New", "York"), ("New", "Jersey"), ("New", "Orleans"), ("New", "Mexico"),
    ("New", "Hampshire"), ("New", "England"), ("New", "Zealand"), ("New", "Delhi"),
    ("San", "Francisco"), ("San", "Diego"), ("San", "Jose"), ("San", "Antonio"),
    ("Los", "Angeles"), ("Las", "Vegas"), ("Hong", "Kong"),
    ("United", "States"), ("United", "Kingdom"),
    ("South", "Korea"), ("North", "Korea"), ("North", "Carolina"), ("South", "Carolina"),
    ("North", "Dakota"), ("South", "Dakota"), ("West", "Virginia"),
    ("Rhode", "Island"), ("Long", "Island"), ("Staten", "Island"),
    ("Costa", "Rica"), ("Puerto", "Rico"), ("Abu", "Dhabi"), ("Tel", "Aviv"),
    ("Salt", "Lake"), ("Kansas", "City"), ("Mexico", "City"), ("Cape", "Town"),
    ("Buenos", "Aires"), ("Santa", "Monica"), ("Santa", "Fe"), ("Santa", "Barbara"),
    ("Palm", "Beach"), ("Fort", "Worth"), ("St.", "Louis"), ("St", "Louis"),
    ("Sri", "Lanka"), ("El", "Salvador"), ("Dominican", "Republic"), ("Czech", "Republic"),
    ("Saudi", "Arabia"), ("South", "Africa"),
    # landmarks / orgs
    ("Central", "Park"), ("Times", "Square"), ("Silicon", "Valley"), ("Wall", "Street"),
    ("Golden", "Gate"), ("Lake", "Tahoe"), ("Grand", "Canyon"), ("Brooklyn", "Bridge"),
    ("White", "House"), ("Fifth", "Avenue"), ("Mount", "Fuji"), ("Mount", "Everest"),
    ("Saint", "Laurent"), ("Louis", "Vuitton"), ("Goldman", "Sachs"), ("Morgan", "Stanley"),
    ("York", "Times"),  # "New York Times": York is kept by "New York", Times by "York Times"
]

def title_glyphs(word):
    """'York' -> ['Y', 'o', 'r', 'k']; 'St.' -> ['S', 't', 'period']"""
    out = []
    for i, ch in enumerate(word):
        if ch == ".":
            out.append("period")
        else:
            out.append(ch.upper() if i == 0 else ch.lower())
    return out

APOS_NAMES = ["O'Brien", "O'Connor", "O'Neill", "O'Reilly", "O'Sullivan", "O'Donnell",
              "O'Doherty", "O'Leary", "O'Keefe", "O'Shea", "D'Angelo", "D'Souza"]
MC_NAMES = ["McDonald", "McCarthy", "McKinsey", "McKenzie", "McLaughlin", "McMahon",
            "McGuire", "McKenna", "McMillan", "McBride", "McLean", "McCoy", "McGee",
            "McGrath", "McCann", "McDaniel", "McIntosh", "McCullough", "McDowell",
            "McPherson", "McIntyre", "McCall", "McClain", "McFarland", "McKnight",
            "MacArthur", "MacDonald", "MacBook", "MacKenzie", "MacMillan"]

def special_name_rules():
    """O'Brien / O’Brien (both capitals kept) and McDonald / MacArthur (inner capital kept)."""
    rules = []
    for n in APOS_NAMES:
        a, b = n.split("'")
        for apo in ("quotesingle", "quoteright"):
            rules.append("ignore sub %s' %s %s %s;" % (a[0], " ".join(a[1:].lower()), apo,
                                                    " ".join([b[0]] + list(b[1:].lower()))))
            rules.append("ignore sub %s %s %s;" % (" ".join(a), apo,
                                                   " ".join([b[0] + "'"] + list(b[1:].lower()))))
    for n in MC_NAMES:
        gs = list(n)  # 'M','c','D',... case as written
        rules.append("ignore sub %s %s;" % (gs[0] + "'", " ".join(gs[1:])))
        i = 2 if n.startswith("Mc") else 3
        rules.append("ignore sub %s %s;" % (" ".join(gs[:i]), " ".join([gs[i] + "'"] + gs[i + 1:])))
    return rules

def initial_rules():
    """Single-letter initials: J.K. Rowling, J. K. Rowling, John F. Kennedy, F. Scott Fitzgerald."""
    U = "@UPALL"
    r = []
    # chained initials: X.Y.  /  X. Y.
    r.append("ignore sub %s' period %s period;" % (U, U))
    r.append("ignore sub %s period %s' period;" % (U, U))
    r.append("ignore sub %s' period space %s period;" % (U, U))
    r.append("ignore sub %s period space %s' period;" % (U, U))
    # "F. Scott" at the very start of text is handled by the locked-glyph lookup (mill_lock)
    # middle initial between two names: "John F. Kennedy" (previous word ends lowercase letter + space)
    NOT_I = "[%s]" % " ".join(c for c in UPPER if c != "I")
    r.append("ignore sub @LOWER space %s' period space %s @LOWER;" % (NOT_I, U))
    # the surname right after initials
    r.append("ignore sub %s period %s period space %s' @LOWER;" % (U, U, U))
    r.append("ignore sub %s period space %s period space %s' @LOWER;" % (U, U, U))
    return r

def honorific_rules():
    """ignore rules that keep the honorific's capital: Dr Patel / Dr. Patel."""
    rules = []
    for h in HONORIFICS:
        gs = title_glyphs(h)
        head = gs[0] + "'"
        tail = gs[1:]
        rules.append("ignore sub %s %s;" % (" ".join([head] + tail), "space @UPALL @LOWER"))
        rules.append("ignore sub %s %s;" % (" ".join([head] + tail), "period space @UPALL @LOWER"))
    return rules

def place_rules():
    """ignore rules for both words of each two-word place (contextual, so standalone
    'New', 'Long', 'United' ... still lowercase)."""
    rules = []
    for a, b in PLACES:
        ga, gb = title_glyphs(a), title_glyphs(b)
        # first word: lookahead = rest of first word + space + second word
        rules.append("ignore sub %s %s;" % (" ".join([ga[0] + "'"] + ga[1:]),
                                            " ".join(["space"] + gb)))
        # second word: backtrack = first word + space (written in text order)
        rules.append("ignore sub %s %s;" % (" ".join(ga + ["space"]),
                                            " ".join([gb[0] + "'"] + gb[1:])))
    return rules

def build_features(names):
    words = load_words()
    protected = [n for n in names if n not in AMBIGUOUS]
    protected_lc = {n.lower() for n in protected}

    L = []
    L.append("languagesystem DFLT dflt;")
    L.append("languagesystem latn dflt;")
    L.append("@UPPER = [%s];" % " ".join(UPPER))
    L.append("@LOWER = [%s];" % " ".join(LOWER))
    L.append("@ALPHA = [@UPPER @LOWER];")
    L.append("@BOUND = [%s];" % " ".join(BOUNDARY_GLYPHS))
    L.append("@LOCK = [%s];" % " ".join(c + ".mill" for c in UPPER))
    L.append("@LOCKNOTI = [%s];" % " ".join(c + ".mill" for c in UPPER if c != "I"))
    L.append("@ANYGLYPH = [%s];" % " ".join(g for g in TTFont(os.path.join(SRC, "Geist-Regular.ttf")).getGlyphOrder() + [c + ".mill" for c in UPPER] if g != ".notdef"))
    L.append("@UPALL = [@UPPER @LOCK];")
    L.append("@ENDWORD = [%s];" % " ".join(sorted(set(BOUNDARY_GLYPHS + ["period", "comma"]))))
    L.append("")
    # 1. ALL CAPS
    L.append("lookup mill_allcaps useExtension {")
    L.append("  sub @UPPER @UPPER' by @LOWER;")
    L.append("  sub @UPPER' @UPPER by @LOWER;")
    L.append("  sub @UPPER @UPPER' quotesingle' [S s] by @LOWER;  # no-op placeholder")
    L.append("} mill_allcaps;")
    # fix: placeholder above is invalid-ish; build properly below instead
    L = [x for x in L if "no-op placeholder" not in x and "fix: placeholder" not in x]
    # possessive ALL CAPS: SARAH'S -> the S after apostrophe follows ' which follows H (upper)
    idx = L.index("} mill_allcaps;")
    L.insert(idx, "  sub @UPPER quotesingle [S]' by s;")
    L.insert(idx + 1, "  sub @UPPER quoteright [S]' by s;")
    L.append("")
    # 2. cue exceptions
    L.append("lookup mill_cue_exc useExtension {")
    cues_for_exc = [c for c in CUES if "".join(c).lower().rstrip(".") in
                    ("hi", "hey", "thanks", "dear", "from", "hello", "meet",
                     "dr", "dr.", "mr", "mr.", "ms", "ms.", "mrs", "mrs.", "prof", "prof.")]
    n_exc = 0
    for cue in cues_for_exc:
        for w in sorted(set(CUE_EXCEPTIONS)):
            first, rest = word_seq(w)
            if not rest:
                continue
            # if the exception word is the start of a protected name (Ok -> Okonkwo),
            # only lowercase it when the word ends there (lookahead = non-letter)
            prefix_of_name = any(n.startswith(w.lower()) and n != w.lower() for n in protected_lc)
            for bt in (cue_backtrack(cue), cue_backtrack_bare(cue)):
                seq = " ".join([bt, first + "'"] + rest)
                if prefix_of_name:
                    seq += " @ENDWORD"
                L.append("  sub %s by %s;" % (seq, first.lower()))
            n_exc += 1
    L.append("} mill_cue_exc;")
    L.append("")
    # 2b. prefix shadows: ordinary words that begin with a protected name
    #     (Same/Sample <- Sam, Tomorrow <- Tom, Done <- Don, Benefit <- Ben, Literally <- Li ...)
    words |= {w.lower() for w in EXTRA_WORDS}
    shadows = set()
    for w in words:
        if not w.isalpha() or w in protected_lc:
            continue
        for k in range(2, len(w)):
            if w[:k] in protected_lc:
                shadows.add(w)
                break
    # a shadow word that is itself the start of a protected name (Johns -> Johnson,
    # Robin -> Robinson) would lowercase that name, so drop it
    shadows = sorted(w for w in shadows
                     if not any(n.startswith(w) and n != w for n in protected_lc))
    L.append("lookup mill_shadow useExtension {")
    # keep second/first words of two-word places that are also shadow words
    # (Island <- Isla, Dominican <- Dominic)
    L.append("  ignore sub R h o d e space I' s l a n d;")
    L.append("  ignore sub L o n g space I' s l a n d;")
    L.append("  ignore sub S t a t e n space I' s l a n d;")
    L.append("  ignore sub D' o m i n i c a n space R e p u b l i c;")
    L.append("  ignore sub T' i m e s space S q u a r e;")
    L.append("  ignore sub Y o r k space T' i m e s;")
    for w in shadows:
        first, rest = word_seq(w.capitalize())
        L.append("  sub %s' %s by %s;" % (first, " ".join(rest), first.lower()))
    # contractions: Don + apostrophe (Don't / Don’t)
    for stem in ["don"]:
        if stem in protected_lc:
            first, rest = word_seq(stem.capitalize())
            for apo in ("quotesingle", "quoteright"):
                L.append("  sub %s' %s %s by %s;" % (first, " ".join(rest), apo, first.lower()))
    L.append("} mill_shadow;")
    L.append("")
    # 4. mill_lock: text-start cues. A cue at the very start of the text has no
    # preceding glyph, so a boundary check can't match there; and after mill_main the
    # information "was this capital originally" is gone. So BEFORE mill_main, swap the
    # capital right after a start-of-text cue for a locked copy (X.mill, same outline)
    # that no lowercase rule touches. Rules are skipped when a letter precedes the cue
    # ("Sushi Was", "Delhi Last") -- those are not cues.
    L.append("lookup mill_lock useExtension {")
    for cue in CUES:
        L.append("  ignore sub @ALPHA %s @UPPER';" % cue_backtrack_bare(cue))
        L.append("  sub %s @UPPER' by @LOCK;" % cue_backtrack_bare(cue))
    # "F. Scott Fitzgerald" at the very start: lock the initial and the following name
    # Start-of-text only: skip when ANY glyph precedes (a letter, space or punctuation),
    # otherwise "... Was I. Then" would treat the sentence-ending "I." as an initial.
    # "I." is never treated as a start-of-text initial either ("I. Then We Left." -> "i. then we left.").
    NOT_I_U = "[%s]" % " ".join(c for c in UPPER if c != "I")
    L.append("  ignore sub @ANYGLYPH %s' period space @UPPER @LOWER;" % NOT_I_U)
    L.append("  sub %s' period space @UPPER @LOWER by @LOCKNOTI;" % NOT_I_U)
    L.append("  ignore sub @ANYGLYPH %s period space @UPPER' @LOWER;" % NOT_I_U)
    L.append("  sub %s period space @UPPER' @LOWER by @LOCK;" % NOT_I_U)
    L.append("} mill_lock;")
    L.append("")
    # 3. main
    L.append("lookup mill_main useExtension {")
    L.append("  # contextual name cues")
    n_cue = 0
    for cue in CUES:
        L.append("  ignore sub %s @UPALL' @LOWER;" % cue_backtrack(cue))
        n_cue += 1
    L.append("")
    L.append("  # honorifics kept capitalized before a capitalized name (Dr Patel, Dr. Patel, Prof. Kim)")
    hon = honorific_rules()
    for r_ in hon:
        L.append("  " + r_)
    L.append("")
    L.append("  # two-word places, both words (New York, San Francisco, St. Louis, ...)")
    plc = place_rules()
    for r_ in plc:
        L.append("  " + r_)
    L.append("")
    L.append("  # curated dictionary (%d entries)" % len(protected))
    for n in protected:
        first, rest = word_seq(n)
        L.append("  ignore sub %s' %s;" % (first, " ".join(rest)) if rest else "  ignore sub %s';" % first)
    L.append("")
    L.append("  # apostrophe surnames (O'Brien / O’Brien) and Mc/Mac names (McDonald, MacBook)")
    for r_ in special_name_rules():
        L.append("  " + r_)
    L.append("")
    L.append("  # initials (J.K. Rowling, J. K. Rowling, John F. Kennedy)")
    for r_ in initial_rules():
        L.append("  " + r_)
    L.append("")
    L.append("  # camelCase / leftover uppercase inside a word (after the ignores above so")
    L.append("  # McDonald / MacArthur keep their inner capital)")
    L.append("  sub @LOWER @UPPER' by @LOWER;")
    L.append("  sub @LOWER quotesingle @UPPER' by @LOWER;")
    L.append("  sub @LOWER quoteright @UPPER' by @LOWER;")
    L.append("")
    L.append("  # default: lowercase everything else")
    L.append("  sub @UPPER' by @LOWER;")
    L.append("} mill_main;")
    L.append("")
    # 5. mill_unlock: locked copies -> normal capitals
    L.append("lookup mill_unlock useExtension {")
    for c in UPPER:
        L.append("  sub %s.mill by %s;" % (c, c))
    L.append("} mill_unlock;")
    L.append("")
    L.append("feature calt {")
    L.append("  lookup mill_allcaps;")
    L.append("  lookup mill_cue_exc;")
    L.append("  lookup mill_shadow;")
    L.append("  lookup mill_lock;")
    L.append("  lookup mill_main;")
    L.append("  lookup mill_unlock;")
    L.append("} calt;")
    L.append("")
    return "\n".join(L), protected, n_cue, n_exc, shadows, len(hon), len(plc)

def add_locked_glyphs(font):
    """Add X.mill = identical copy of capital X (unencoded) used as 'locked capital'."""
    order = font.getGlyphOrder()
    glyf = font["glyf"]
    hmtx = font["hmtx"]
    new = []
    for c in UPPER:
        gname = c + ".mill"
        if gname in order:
            continue
        glyf[gname] = glyf[c]
        hmtx[gname] = hmtx[c]
        new.append(gname)
    font.setGlyphOrder(font.getGlyphOrder())  # sync glyf.glyphOrder with new glyphs
    font["maxp"].numGlyphs = len(font.getGlyphOrder())

def merge_gsub(font, orig_gsub):
    """Append the calt feature + its lookups to the original GSUB."""
    new = font["GSUB"].table
    base = orig_gsub.table
    offset = len(base.LookupList.Lookup)
    def bump(obj, depth=0):
        if obj is None or depth > 8 or isinstance(obj, (str, int, float, bytes)):
            return
        if isinstance(obj, list):
            for it in obj:
                bump(it, depth + 1)
            return
        if hasattr(obj, "LookupListIndex") and hasattr(obj, "SequenceIndex"):
            obj.LookupListIndex += offset
            return
        if hasattr(obj, "__dict__"):
            for k, v in vars(obj).items():
                if k.startswith("_"):
                    continue
                bump(v, depth + 1)
    for lk in new.LookupList.Lookup:
        for st in lk.SubTable:
            inner = st.ExtSubTable if lk.LookupType == 7 else st
            bump(inner)
    base.LookupList.Lookup.extend(new.LookupList.Lookup)
    base.LookupList.LookupCount = len(base.LookupList.Lookup)
    calt = [fr for fr in new.FeatureList.FeatureRecord if fr.FeatureTag == "calt"][0]
    calt.Feature.LookupListIndex = [i + offset for i in calt.Feature.LookupListIndex]
    base.FeatureList.FeatureRecord.append(calt)
    base.FeatureList.FeatureCount = len(base.FeatureList.FeatureRecord)
    idx = len(base.FeatureList.FeatureRecord) - 1
    for sr in base.ScriptList.ScriptRecord:
        langsyses = []
        if sr.Script.DefaultLangSys:
            langsyses.append(sr.Script.DefaultLangSys)
        langsyses += [lr.LangSys for lr in sr.Script.LangSysRecord]
        for ls in langsyses:
            if idx not in ls.FeatureIndex:
                ls.FeatureIndex.append(idx)
                ls.FeatureIndex.sort(key=lambda i: base.FeatureList.FeatureRecord[i].FeatureTag)
                ls.FeatureCount = len(ls.FeatureIndex)
    # lookups run in LookupList order, and Geist's 'liga' (fi, fl, ff, tt) would run
    # before calt and break sequences like "Benefit"/"Matthew"/"Scott". Move the calt
    # lookups to the front and remap every nested lookup reference accordingly.
    n_new = len(new.LookupList.Lookup)
    total = len(base.LookupList.Lookup)
    perm = list(range(offset, total)) + list(range(0, offset))
    remap = {old_i: new_i for new_i, old_i in enumerate(perm)}
    def rebump(obj, depth=0):
        if obj is None or depth > 8 or isinstance(obj, (str, int, float, bytes)):
            return
        if isinstance(obj, list):
            for it in obj:
                rebump(it, depth + 1)
            return
        if hasattr(obj, "LookupListIndex") and hasattr(obj, "SequenceIndex"):
            obj.LookupListIndex = remap[obj.LookupListIndex]
            return
        if hasattr(obj, "__dict__"):
            for k, v in vars(obj).items():
                if k.startswith("_"):
                    continue
                rebump(v, depth + 1)
    lookups = [base.LookupList.Lookup[i] for i in perm]
    for lk in lookups:
        for st in lk.SubTable:
            inner = st.ExtSubTable if lk.LookupType == 7 else st
            rebump(inner)
    base.LookupList.Lookup = lookups
    for fr in base.FeatureList.FeatureRecord:
        fr.Feature.LookupListIndex = [remap[i] for i in fr.Feature.LookupListIndex]
    font["GSUB"].table = base

def rename(font, style):
    name = font["name"]
    fam = "Millennial Sans"
    ps = "MillennialSans-%s" % style
    full = "%s %s" % (fam, style)
    vals = {
        1: fam, 2: style, 3: "1.000;MLNL;%s" % ps, 4: full, 6: ps,
        16: fam, 17: style,
        10: "Millennial Sans: a modified version of Geist Sans (OFL) that lowercases most "
            "letters via contextual alternates (calt) while keeping names capitalized.",
    }
    for nid, v in vals.items():
        name.setName(v, nid, 3, 1, 0x409)
        name.setName(v, nid, 1, 0, 0)
    # drop variable/typographic leftovers if any
    for rec in list(name.names):
        if rec.nameID in (21, 22, 25):
            name.removeNames(rec.nameID)

def build(style):
    src = os.path.join(SRC, "Geist-%s.ttf" % style)
    font = TTFont(src)
    add_locked_glyphs(font)
    names = load_names()
    fea, protected, n_cue, n_exc, shadows, n_hon, n_plc = build_features(names)
    open(os.path.join(HERE, "shadow_words.txt"), "w").write("\n".join(shadows) + "\n")
    feap = os.path.join(HERE, "millennial.fea")
    open(feap, "w").write(fea)
    # keep Geist's original layout tables (kerning, ligatures, GDEF); the feature file
    # only adds 'calt', so merge it into the existing GSUB instead of replacing it.
    _src = TTFont(src)
    orig_gsub = _src["GSUB"]
    orig_gdef = _src["GDEF"] if "GDEF" in _src else None
    orig_gpos = _src["GPOS"] if "GPOS" in _src else None
    addOpenTypeFeaturesFromString(font, fea)
    merge_gsub(font, orig_gsub)
    if orig_gdef is not None:
        font["GDEF"] = orig_gdef
    if orig_gpos is not None:
        font["GPOS"] = orig_gpos
    rename(font, style)
    out = os.path.join(HERE, "MillennialSans-%s.ttf" % style)
    font.save(out)
    w = TTFont(out)
    w.flavor = "woff2"
    w.save(os.path.join(HERE, "MillennialSans-%s.woff2" % style))
    return protected, n_cue, n_exc, shadows, n_hon, n_plc

if __name__ == "__main__":
    protected, n_cue, n_exc, shadows, n_hon, n_plc = build("Regular")
    build("Bold")
    json.dump({"honorific_rules": n_hon, "place_rules": n_plc, "shadow_words": len(shadows), "protected": protected, "cue_rules": n_cue, "cue_exception_rules": n_exc},
              open(os.path.join(HERE, "build_stats.json"), "w"), indent=1)
    print("shadow words:", len(shadows), "protected names:", len(protected), "cue rules:", n_cue, "cue exception rules:", n_exc, "honorific rules:", n_hon, "place rules:", n_plc)
