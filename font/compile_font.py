#!/usr/bin/env python3
"""Compile Millennial Sans (Regular and Bold) from OFL Geist Sans with a quantized
char-n-gram FST, positional prior, contextual cues, and compact core whitelist."""
import json, os, time, zipfile
from fontTools.ttLib import TTFont
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString

HERE = os.path.dirname(os.path.abspath(__file__))
V1_DIR = "/workspace/millennial-sans"
GEIST_DIR = os.path.join(V1_DIR, "geist", "geist-font", "Geist", "ttf")
OFL_PATH = os.path.join(V1_DIR, "OFL.txt")

UPPER = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
LOWER = UPPER.lower()

BOUNDARY_GLYPHS = [
    "space", "comma", "period", "exclam", "question", "colon", "semicolon",
    "parenleft", "bracketleft", "braceleft", "quotedbl", "quotesingle",
    "quotedblleft", "quoteleft", "hyphen", "endash", "emdash", "slash",
    "asterisk", "underscore", "quoteright", "quotedblright", "ellipsis",
    "parenright", "bracketright", "braceright", "backslash",
    "guillemotleft", "guillemotright", "guilsinglleft", "guilsinglright",
    "uni00A0", "bullet", "bar", "at", "numbersign",
]

CORE_WHITELIST_RAW = """
Adam Alex Alice Amanda Amy Andrew Angela Anna Anthony Ashley Barbara Ben Benjamin
Beth Betty Brandon Brian Bruce Carl Carol Catherine Charles Charlotte Chris Christina
Christine Christopher Claire Daniel David Deborah Denise Diana Diane Donna Dorothy
Dylan Edward Elena Elizabeth Emily Emma Eric Ethan Eva Evelyn Frank Gabriel George
Hannah Heather Helen Henry Jack Jacob James Jane Jason Jennifer Jessica Joe Joel John
Jonathan Jordan Joseph Joshua Julia Julie Justin Karen Kate Katherine Kathleen Katie
Keith Kelly Kenneth Kevin Kim Kimberly Kyle Laura Lauren Lawrence Liam Linda Lisa
Logan Lucas Lucy Luke Madison Margaret Maria Marie Marilyn Martha Mary Matthew Megan
Melissa Michael Michelle Mike Morgan Nancy Natalie Nathan Nicholas Nicole Noah Olivia
Owen Pamela Patricia Patrick Paul Peter Philip Rachel Rebecca Richard Robert Robin
Roger Ronald Ruth Ryan Samantha Samuel Sandra Sara Sarah Scott Sean Sharon Sophia
Stephanie Stephen Steven Susan Taylor Thomas Tim Timothy Tyler Victoria Vincent
Virginia Walter William Zoe Maya Priya Devon
America American Africa African Asia Asian Europe European Australia Australian
Boston Brooklyn Chicago Dallas Denver Detroit Houston London Madrid Manhattan Miami
Milan Montreal Moscow Mumbai Munich Paris Philadelphia Phoenix Portland Prague Rome
Seattle Seoul Shanghai Singapore Sydney Tokyo Toronto Vancouver Vienna Warsaw Zurich
California Colorado Florida Georgia Illinois Indiana Kansas Kentucky Louisiana Maine
Maryland Massachusetts Michigan Minnesota Missouri Montana Nebraska Nevada Ohio
Oklahoma Oregon Pennsylvania Tennessee Texas Utah Vermont Virginia Washington
Wisconsin Wyoming
Apple Google Microsoft Amazon Meta Netflix Spotify GitHub Slack Zoom Adobe Tesla
Disney Nike Uber Airbnb OpenAI Anthropic Cloudflare Shopify Discord Reddit Twitch
Venmo
"""

MONTHS_DAYS = [
    "January", "February", "March", "April", "May", "June",
    "July", "August", "September", "October", "November", "December",
    "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday",
]

# High-frequency ordinary English words that otherwise score >= 6 in the char-n-gram FST
NEGATIVE_OVERRIDES = sorted(set([
    "Cannot", "Anyone", "Yesterday", "Customer", "Maybe", "Millennial", "Millennials",
    "Has", "Which", "Number", "Group", "Much", "Media", "Personal", "Value",
    "Model", "Human", "Cart", "Person", "Password", "Hard", "Seller",
    "Analysis", "Similar", "Further", "Conference", "Calendar", "Written",
    "Via", "Risk", "Manager", "Church", "Purchase", "Hardware", "Agency",
    "Casino", "Certain", "Gas", "Sellers", "Machine", "Foreign", "Schedule",
    "Cameras", "Safe", "Telephone", "Publisher", "Larger", "Kitchen",
    "Excellent", "Hair", "Basis", "Partners", "Restaurants", "Owner",
    "Grade", "Longer", "Northern", "Panel", "Protein", "Partner", "Born",
    "Yourself", "Regarding", "Families", "Galleries", "Agencies",
    "Magazines", "Relevant", "Guidelines", "Random", "Listen", "Currency",
    "Satellite", "Label", "Apparel", "Generally", "Himself", "Guarantee",
    "Keyword", "Fuel", "Attorney", "Thousands", "Apartments", "Began",
    "Machines", "Merchant", "Campaign", "Marine", "Challenge", "Touch",
    "Multimedia", "Rank", "Virus", "Baseball", "Chart", "Variable",
    "Wholesale", "Earlier", "Delete", "Personnel", "Maintain", "Tourism",
    "Miscellaneous", "Criteria", "Behavior", "Checkout", "Broken",
    "Partnership", "Apartment", "Designer", "Married", "Sharing",
]))

PROPER_ACRONYMS = [
    "AIM", "NYC", "LA", "SF", "USA", "UK", "MTV", "HBO", "ESPN", "IBM", "NASA",
    "NBA", "NFL", "MIT", "NYU", "UCLA", "CNN", "BBC", "NPR", "FBI", "CIA",
]

HONORIFICS = ["Mr", "Ms", "Mrs", "Dr", "Prof", "Sen", "Rep", "Gov", "Pres", "Rev"]
CUES_TITLE = ["Mr", "Ms", "Mrs", "Dr", "Prof", "Sen", "Rep", "Gov", "Pres", "Rev",
              "Aunt", "Uncle", "Cousin", "Coach"]
CUES_GREET = ["Hi", "Hey", "Hello", "Dear", "Meet", "From", "Thanks", "Thank",
              "Ask", "Tell", "Call", "Text", "Email", "Ping", "cc"]
CUE_EXCEPTIONS = [
    "Everyone", "Everybody", "Team", "Folks", "Guys", "All", "Friends", "Yall",
    "There", "Again", "Quick", "Just", "So", "Sorry", "Happy", "Good", "Hope",
    "Here", "How", "What", "When", "Where", "Why", "Can", "Could", "Would",
    "Please", "Thanks", "Thank", "For", "To", "The", "My", "Our", "Your",
    "This", "That", "It", "We", "You", "Me", "Us", "Him", "Her", "Them",
    "God", "Goodness", "Heavens", "Both", "Anyone", "Someone",
]

PLACES = [
    ("New", "York"), ("New", "Jersey"), ("New", "Orleans"), ("New", "England"),
    ("New", "Mexico"), ("New", "Zealand"), ("New", "Haven"), ("New", "Delhi"),
    ("San", "Francisco"), ("San", "Diego"), ("San", "Jose"), ("San", "Antonio"),
    ("Los", "Angeles"), ("Las", "Vegas"), ("El", "Paso"), ("Santa", "Monica"),
    ("Santa", "Clara"), ("Santa", "Cruz"), ("Santa", "Fe"), ("Palo", "Alto"),
    ("Mountain", "View"), ("Menlo", "Park"), ("Central", "Park"), ("Times", "Square"),
    ("Wall", "Street"), ("Fifth", "Avenue"), ("Silicon", "Valley"), ("Golden", "Gate"),
    ("Brooklyn", "Bridge"), ("Lake", "Tahoe"), ("Mount", "Fuji"), ("Grand", "Canyon"),
    ("United", "States"), ("United", "Kingdom"), ("South", "Korea"), ("North", "Korea"),
    ("Hong", "Kong"), ("Rio", "Grande"), ("Costa", "Rica"), ("Puerto", "Rico"),
    ("Long", "Island"), ("Rhode", "Island"), ("Staten", "Island"), ("Coney", "Island"),
    ("Salt", "Lake"), ("Kansas", "City"), ("Mexico", "City"), ("Jersey", "City"),
    ("Trader", "Joe"),
]

def add_state_glyphs(font, max_state=10):
    order = font.getGlyphOrder()
    glyf = font["glyf"]
    hmtx = font["hmtx"]
    suffixes = ["mill", "low"] + [f"s{k}" for k in range(max_state + 1)]
    for suf in suffixes:
        for c in UPPER:
            gname = f"{c}.{suf}"
            if gname not in order:
                glyf[gname] = glyf[c]
                hmtx[gname] = hmtx[c]
    font.setGlyphOrder(font.getGlyphOrder())
    font["maxp"].numGlyphs = len(font.getGlyphOrder())

def build_fea(model):
    q_weights = model["quantized_weights"]
    max_state = model["max_state"]
    init_sent = model["init_sentence"]
    init_mid = model["init_midsentence"]
    threshold = model["threshold"]

    heldout = set()
    for v in model["heldout"].values():
        heldout.update(w.lower() for w in v)

    whitelist = []
    seen = set()
    for w in CORE_WHITELIST_RAW.split():
        wl = w.lower()
        if w.isascii() and w.isalpha() and len(w) > 1 and w[0].isupper() and wl not in heldout and wl not in seen:
            seen.add(wl)
            whitelist.append(w)

    L = []
    L.append("languagesystem DFLT dflt;")
    L.append("languagesystem latn dflt;")
    L.append("@UPPER = [%s];" % " ".join(UPPER))
    L.append("@LOWER = [%s];" % " ".join(LOWER))
    L.append("@ALPHA = [@UPPER @LOWER];")
    L.append("@BOUND = [%s];" % " ".join(BOUNDARY_GLYPHS))
    L.append("@LOCK = [%s];" % " ".join(f"{c}.mill" for c in UPPER))
    L.append("@LOCKNOTI = [%s];" % " ".join(f"{c}.mill" for c in UPPER if c != "I"))
    L.append("@FORCE_LOW = [%s];" % " ".join(f"{c}.low" for c in UPPER))
    for k in range(max_state + 1):
        L.append(f"@S{k} = [%s];" % " ".join(f"{c}.s{k}" for c in UPPER))
    L.append("@S_ALL = [%s];" % " ".join(f"@S{k}" for k in range(max_state + 1)))
    for c in UPPER:
        L.append(f"@S_{c} = [%s];" % " ".join(f"{c}.s{k}" for k in range(max_state + 1)))
    L.append("@UPALL = [@UPPER @LOCK];")
    L.append("@ANY_INIT_UP = [@S_ALL @FORCE_LOW @LOCK];")
    L.append("")

    for delta, name in [(1, "step_p1"), (2, "step_p2"), (3, "step_p3"),
                        (-1, "step_m1"), (-2, "step_m2"), (-3, "step_m3")]:
        L.append(f"lookup {name} {{")
        for k in range(max_state + 1):
            nk = max(0, min(max_state, k + delta))
            if nk != k:
                L.append(f"  sub @S{k} by @S{nk};")
        L.append(f"}} {name};")
        L.append("")

    # Proper-noun acronyms (AIM, NYC, MTV...) stay ALL CAPS in normal prose.
    # They are locked before the ALL CAPS sweep, unless they sit inside a
    # shouting run (an ALL CAPS word right before or after, e.g. "OMG AIM IS DOWN")
    # or are glued to another letter. Chat slang (BRB, OMG, TTYL...) is not listed.
    L.append("lookup mill_acronym_lock useExtension {")
    for ac in sorted(PROPER_ACRONYMS, key=len, reverse=True):
        ag = list(ac)
        rest = " ".join(ag[1:])
        L.append("  ignore sub @ALPHA %s' %s;" % (ag[0], rest))
        L.append("  ignore sub %s' %s @ALPHA;" % (ag[0], rest))
        L.append("  ignore sub @UPPER space %s' %s;" % (ag[0], rest))
        L.append("  ignore sub %s' %s space @UPPER;" % (ag[0], rest))
        # lock one letter at a time (multiple substitution is not allowed):
        # the first letter, then each following letter only if the previous is locked
        L.append("  sub %s' %s by %s.mill;" % (ag[0], rest, ag[0]))
        for i in range(1, len(ag)):
            before = " ".join(c + ".mill" for c in ag[:i])
            after = " ".join(ag[i + 1:])
            L.append("  sub %s %s' %s by %s.mill;" % (before, ag[i], after, ag[i]))
    L.append("} mill_acronym_lock;")
    L.append("")

    L.append("lookup mill_allcaps useExtension {")
    L.append("  sub @UPPER @UPPER' by @LOWER;")
    L.append("  sub @UPPER' @UPPER by @LOWER;")
    L.append("  sub @UPPER quotesingle [S]' by s;")
    L.append("  sub @UPPER quoteright [S]' by s;")
    L.append("} mill_allcaps;")
    L.append("")

    L.append("lookup mill_cue_exc useExtension {")
    for cue in CUES_GREET:
        cg = [f"[{cue[0]} {cue[0].lower()}]"] + list(cue[1:])
        for exc in CUE_EXCEPTIONS:
            eg = list(exc)
            L.append("  sub %s space %s' %s by %s.low;" % (" ".join(cg), eg[0], " ".join(eg[1:]), eg[0]))
    L.append("} mill_cue_exc;")
    L.append("")

    L.append("lookup mill_lock useExtension {")
    for h in HONORIFICS:
        hg = list(h)
        L.append("  sub %s' %s space @UPALL @LOWER by %s.mill;" % (hg[0], " ".join(hg[1:]), hg[0]))
        L.append("  sub %s' %s period space @UPALL @LOWER by %s.mill;" % (hg[0], " ".join(hg[1:]), hg[0]))
    for cue in CUES_TITLE:
        cg = [f"[{cue[0]} {cue[0].lower()} {cue[0]}.mill]"] + list(cue[1:])
        L.append("  sub %s space @UPPER' @LOWER by @LOCK;" % " ".join(cg))
        L.append("  sub %s period space @UPPER' @LOWER by @LOCK;" % " ".join(cg))
    for cue in CUES_GREET:
        cg = [f"[{cue[0]} {cue[0].lower()}]"] + list(cue[1:])
        L.append("  sub %s space @UPPER' @LOWER by @LOCK;" % " ".join(cg))
    for a, b in PLACES:
        ga, gb = list(a), list(b)
        L.append("  sub %s' %s space %s by %s.mill;" % (ga[0], " ".join(ga[1:]), " ".join(gb), ga[0]))
        L.append("  sub %s.mill %s space %s' %s by %s.mill;" % (ga[0], " ".join(ga[1:]), gb[0], " ".join(gb[1:]), gb[0]))
    NOT_I = "[%s]" % " ".join(c for c in UPPER if c != "I")
    L.append("  sub @UPPER' period @UPALL period by @LOCK;")
    L.append("  sub @LOCK period @UPPER' period by @LOCK;")
    L.append("  sub @UPPER' period space @UPALL period by @LOCK;")
    L.append("  sub @LOCK period space @UPPER' period by @LOCK;")
    L.append("  sub @LOCK period @LOCK period space @UPPER' @LOWER by @LOCK;")
    L.append("  sub @LOCK period space @LOCK period space @UPPER' @LOWER by @LOCK;")
    L.append(f"  sub @LOWER space {NOT_I}' period space @UPALL @LOWER by @LOCKNOTI;")
    L.append("  sub O' [quotesingle quoteright] @UPPER @LOWER by O.mill;")
    L.append("  sub O.mill [quotesingle quoteright] @UPPER' @LOWER by @LOCK;")
    L.append("  sub M' c @UPPER @LOWER by M.mill;")
    L.append("  sub M.mill c @UPPER' @LOWER by @LOCK;")
    L.append("  sub M' a c @UPPER @LOWER by M.mill;")
    L.append("  sub M.mill a c @UPPER' @LOWER by @LOCK;")
    for w in sorted(whitelist, key=len, reverse=True):
        wg = list(w)
        L.append("  ignore sub %s' %s @ALPHA;" % (wg[0], " ".join(wg[1:])))
        L.append("  sub %s' %s by %s.mill;" % (wg[0], " ".join(wg[1:]), wg[0]))
    L.append("} mill_lock;")
    L.append("")

    L.append("lookup mill_camel useExtension {")
    L.append("  sub @LOWER @UPPER' by @LOWER;")
    L.append("} mill_camel;")
    L.append("")

    L.append("lookup mill_force_lower useExtension {")
    L.append("  ignore sub I' @ALPHA;")
    L.append("  sub I' by I.low;")
    for m in sorted(set(MONTHS_DAYS + NEGATIVE_OVERRIDES), key=len, reverse=True):
        mg = list(m)
        L.append("  ignore sub %s' %s @ALPHA;" % (mg[0], " ".join(mg[1:])))
        L.append("  sub %s' %s by %s.low;" % (mg[0], " ".join(mg[1:]), mg[0]))
    L.append("} mill_force_lower;")
    L.append("")

    L.append("lookup ml_init_prior useExtension {")
    for nlow in range(0, 15):
        lows = (" " + " ".join(["@LOWER"] * nlow)) if nlow > 0 else ""
        L.append(f"  sub @ANY_INIT_UP{lows} space @UPPER' by @S{init_sent};")
        L.append(f"  sub @ANY_INIT_UP{lows} comma space @UPPER' by @S{init_sent};")
        L.append(f"  sub @ANY_INIT_UP{lows} [quotesingle quoteright] s space @UPPER' by @S{init_sent};")
    L.append(f"  sub @LOWER space @UPPER' by @S{init_mid};")
    L.append(f"  sub @LOWER space [quotedbl quotedblleft parenleft] @UPPER' by @S{init_mid};")
    L.append(f"  sub @LOWER [comma colon semicolon emdash endash slash] space @UPPER' by @S{init_mid};")
    L.append(f"  sub @UPPER' by @S{init_sent};")
    L.append("} ml_init_prior;")
    L.append("")

    def step_name(q):
        return f"step_p{q}" if q > 0 else f"step_m{-q}"

    by_group = {"pre2": [], "pre3": [], "pre4": [], "suf2": [], "suf3": [], "suf4": [], "int2": [], "int3": []}
    for fname, q in sorted(q_weights.items()):
        g, ng = fname.split(":", 1)
        if g in by_group:
            by_group[g].append((ng, q))

    ml_lookups = []
    for g in ["pre2", "pre3", "pre4"]:
        items = by_group[g]
        if not items:
            continue
        lk = f"ml_{g}"
        ml_lookups.append(lk)
        L.append(f"lookup {lk} useExtension {{")
        for ng, q in items:
            c0 = ng[0].upper()
            rest = " ".join(list(ng[1:]))
            L.append(f"  sub @S_{c0}' lookup {step_name(q)} {rest};")
        L.append(f"}} {lk};")
        L.append("")

    for g, mlen, max_gap in [("suf2", 2, 11), ("suf3", 3, 10), ("suf4", 4, 9)]:
        items = by_group[g]
        if not items:
            continue
        lk = f"ml_{g}"
        ml_lookups.append(lk)
        L.append(f"lookup {lk} useExtension {{")
        for gap in range(max_gap, 0, -1):
            gaps = " ".join(["@LOWER"] * gap)
            for ng, q in items:
                ngs = " ".join(list(ng))
                L.append(f"  ignore sub @S_ALL' {gaps} {ngs} @ALPHA;")
                L.append(f"  sub @S_ALL' lookup {step_name(q)} {gaps} {ngs};")
        L.append(f"}} {lk};")
        L.append("")

    if by_group["int2"]:
        for pos in range(1, 7):
            lk = f"ml_int2_p{pos}"
            ml_lookups.append(lk)
            L.append(f"lookup {lk} useExtension {{")
            gaps = (" ".join(["@LOWER"] * (pos - 1)) + " ") if pos > 1 else ""
            for ng, q in by_group["int2"]:
                ngs = " ".join(list(ng))
                L.append(f"  sub @S_ALL' lookup {step_name(q)} {gaps}{ngs};")
            L.append(f"}} {lk};")
            L.append("")

    if by_group["int3"]:
        for pos in range(1, 6):
            lk = f"ml_int3_p{pos}"
            ml_lookups.append(lk)
            L.append(f"lookup {lk} useExtension {{")
            gaps = (" ".join(["@LOWER"] * (pos - 1)) + " ") if pos > 1 else ""
            for ng, q in by_group["int3"]:
                ngs = " ".join(list(ng))
                L.append(f"  sub @S_ALL' lookup {step_name(q)} {gaps}{ngs};")
            L.append(f"}} {lk};")
            L.append("")

    L.append("lookup ml_threshold {")
    for k in range(max_state + 1):
        if k >= threshold:
            L.append(f"  sub @S{k} by @UPPER;")
        else:
            L.append(f"  sub @S{k} by @LOWER;")
    L.append("  sub @FORCE_LOW by @LOWER;")
    L.append("  sub @LOCK by @UPPER;")
    L.append("} ml_threshold;")
    L.append("")

    L.append("feature calt {")
    for lk in ["mill_acronym_lock", "mill_allcaps", "mill_cue_exc", "mill_lock", "mill_camel",
               "mill_force_lower", "ml_init_prior"] + ml_lookups + ["ml_threshold"]:
        L.append(f"  lookup {lk};")
    L.append("} calt;")
    L.append("")

    return "\n".join(L), len(whitelist), len(NEGATIVE_OVERRIDES), len(ml_lookups)

def merge_gsub(font, orig_gsub):
    new = font["GSUB"].table
    base = orig_gsub.table
    offset = len(base.LookupList.Lookup)

    def bump(obj, delta, depth=0):
        if obj is None or depth > 8 or isinstance(obj, (str, int, float, bytes)):
            return
        if isinstance(obj, list):
            for it in obj:
                bump(it, delta, depth + 1)
            return
        if hasattr(obj, "LookupListIndex") and hasattr(obj, "SequenceIndex"):
            obj.LookupListIndex += delta
            return
        if hasattr(obj, "__dict__"):
            for k, v in vars(obj).items():
                if not k.startswith("_"):
                    bump(v, delta, depth + 1)

    for lk in new.LookupList.Lookup:
        for st in lk.SubTable:
            inner = st.ExtSubTable if lk.LookupType == 7 else st
            bump(inner, offset)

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
                if not k.startswith("_"):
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
    ps = f"MillennialSans-{style}"
    vals = {
        1: fam, 2: style, 3: f"1.000;MLNL;{ps}", 4: f"{fam} {style}", 6: ps,
        16: fam, 17: style,
        10: "Millennial Sans: a modified version of Geist Sans (OFL) that lowercases most "
            "capitals via OpenType contextual alternates (calt) while preserving names, places, and brands.",
    }
    for nid, v in vals.items():
        name.setName(v, nid, 3, 1, 0x409)
        name.setName(v, nid, 1, 0, 0)
    for rec in list(name.names):
        if rec.nameID in (21, 22, 25):
            name.removeNames(rec.nameID)

def build_style(style, fea, max_state):
    src = os.path.join(GEIST_DIR, f"Geist-{style}.ttf")
    font = TTFont(src)
    add_state_glyphs(font, max_state=max_state)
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

    out_dir = os.path.join(HERE, "dist_fonts")
    os.makedirs(out_dir, exist_ok=True)
    out_ttf = os.path.join(out_dir, f"MillennialSans-{style}.ttf")
    out_woff2 = os.path.join(out_dir, f"MillennialSans-{style}.woff2")
    font.save(out_ttf)
    w = TTFont(out_ttf)
    w.flavor = "woff2"
    w.save(out_woff2)
    return {
        "style": style,
        "glyphs": len(font.getGlyphOrder()),
        "gsub_lookups": len(font["GSUB"].table.LookupList.Lookup),
        "ttf_kb": round(os.path.getsize(out_ttf) / 1024, 1),
        "woff2_kb": round(os.path.getsize(out_woff2) / 1024, 1),
        "ttf": out_ttf,
        "woff2": out_woff2,
    }

def main():
    t0 = time.time()
    model = json.load(open(os.path.join(HERE, "model.json")))
    fea, n_wl, n_neg, n_ml = build_fea(model)
    with open(os.path.join(HERE, "millennial.fea"), "w") as f:
        f.write(fea)
    print(f"Generated millennial.fea ({len(fea):,} bytes, whitelist={n_wl}, neg_overrides={n_neg}, ml_lookups={n_ml})")

    reg = build_style("Regular", fea, model["max_state"])
    bold = build_style("Bold", fea, model["max_state"])

    zip_path = os.path.join(HERE, "dist_fonts", "MillennialSans-fonts.zip")
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for p in [reg["ttf"], reg["woff2"], bold["ttf"], bold["woff2"]]:
            zf.write(p, os.path.basename(p))
        zf.write(OFL_PATH, "OFL.txt")

    print(f"Compiled Regular & Bold + zip in {time.time() - t0:.2f}s")
    print("Regular:", {k: reg[k] for k in ["glyphs", "gsub_lookups", "ttf_kb", "woff2_kb"]})
    print("Bold   :", {k: bold[k] for k in ["glyphs", "gsub_lookups", "ttf_kb", "woff2_kb"]})
    print(f"Zip    : {os.path.getsize(zip_path)/1024:.1f} KB")

if __name__ == "__main__":
    main()
