#!/usr/bin/env python3
"""Shape test sentences with HarfBuzz and compare to expected output."""
import sys, os, uharfbuzz as hb
from fontTools.ttLib import TTFont
HERE = os.path.dirname(os.path.abspath(__file__))

def make(path):
    blob = hb.Blob.from_file_path(path)
    face = hb.Face(blob)
    font = hb.Font(face)
    order = TTFont(path).getGlyphOrder()
    return font, order

def shape(font, order, text, features=None):
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    hb.shape(font, buf, features)
    out = []
    for info in buf.glyph_infos:
        gname = order[info.codepoint]
        out.append(gname)
    return out

from fontTools.ttLib import TTFont as _TT
from fontTools.agl import toUnicode as _agl
_CMAP = {g: chr(cp) for cp, g in _TT(os.path.join(HERE, "MillennialSans-Regular.ttf")).getBestCmap().items()} if "HERE" in globals() else None

def _g2t(g):
    if g.endswith(".mill"): g = g[:-5]
    if g in ("fi", "fl"): return g
    if ".liga" in g:
        return "".join(_g2t(p) for p in g.split(".")[0].split("_"))
    if _CMAP and g in _CMAP: return _CMAP[g]
    u = _agl(g)
    if u: return u
    return "<%s>" % g

def glyphs_to_text(gs):
    return "".join(_g2t(g) for g in gs)

TESTS = [
 ("I Literally Cannot Believe Maya And Priya Canceled Brooklyn Plans To Stay In.", "i literally cannot believe Maya and Priya canceled Brooklyn plans to stay in."),
 ("Hey Priya, Did You See What Sarah Said In The Group Chat Today?", "hey Priya, did you see what Sarah said in the group chat today?"),
 ("OMG WAIT WHAT IS HAPPENING RIGHT NOW", "omg wait what is happening right now"),
 ("Hi Team, Per My Last Email, Please Review The Same Deck Tomorrow With Alex And Sam.", "hi team, per my last email, please review the same deck tomorrow with Alex and Sam."),
 ("Dr. Patel Met Alex At Google Yesterday.", "Dr. Patel met Alex at Google yesterday."),
 ("Thanks Everyone! Hey Guys, Hi All. Hey There.", "thanks everyone! hey guys, hi all. hey there."),
 ("SARAH AND MAYA ARE IN NYC", "sarah and maya are in nyc"),
 ("On Monday In January We Flew To Paris.", "on monday in january we flew to Paris."),
 ("Dear Morgan, Thanks For Meeting Walsh. No Worries If Not.", "dear Morgan, thanks for meeting Walsh. no worries if not."),
 ("iPhone And MacBook Are From Apple.", "iphone and MacBook are from Apple."),
 ("Please Check The Sample And The Path, Then Dance.", "please check the sample and the path, then dance."),
 ("Can You Ask Sam And Tom Tomorrow? Don't Forget Dan.", "can you ask Sam and Tom tomorrow? don't forget Dan."),
 ("Hi Ximena, Meet Zoltan From Cursor.", "hi Ximena, meet Zoltan from Cursor."),
 ("Mrs. Johnson Called Mr. Smith.", "Mrs. Johnson called Mr. Smith."),
 ("New York Is Cold; I Love It.", "New York is cold; i love it."),
 ("Maya’s Laptop And SARAH'S Phone.", "Maya’s laptop and sarah's phone."),
 ("Done. Benefit. Maximum. Robot.", "done. benefit. maximum. robot."),
]

# --- honorifics: the honorific AND the following name stay capitalized
HONORIFIC_TESTS = [
 ("Dr Patel", "Dr Patel"),
 ("Dr. Patel", "Dr. Patel"),
 ("Mr Smith", "Mr Smith"),
 ("Mr. Smith", "Mr. Smith"),
 ("Ms Lee", "Ms Lee"),
 ("Ms. Lee", "Ms. Lee"),
 ("Mrs Lee", "Mrs Lee"),
 ("Mrs. Johnson", "Mrs. Johnson"),
 ("Prof Kim", "Prof Kim"),
 ("Prof. Kim", "Prof. Kim"),
 ("Dr Zoltan Said Hi.", "Dr Zoltan said hi."),
 ("Prof. Quillon And Mr. Smith Met Dr Okonkwo.", "Prof. Quillon and Mr. Smith met Dr Okonkwo."),
 ("I Saw Dr Patel And Dr. Chen Today.", "i saw Dr Patel and Dr. Chen today."),
 # honorific not followed by a capitalized word -> lowercased
 ("Ask The Dr Later.", "ask the dr later."),
 ("Dr. lowercase name", "dr. lowercase name"),
 ("DR PATEL AND MR SMITH", "dr patel and mr smith"),
 ("Drive To Work, Mister.", "drive to work, mister."),
]

# --- two-word places: both words capitalized, standalone first words lowercased
PLACE_LIST = [
 "New York", "New Jersey", "New Orleans", "New Mexico", "New Hampshire", "New England",
 "New Zealand", "New Delhi", "San Francisco", "San Diego", "San Jose", "San Antonio",
 "Los Angeles", "Las Vegas", "Hong Kong", "United States", "United Kingdom", "South Korea",
 "North Korea", "North Carolina", "South Carolina", "North Dakota", "South Dakota",
 "West Virginia", "Rhode Island", "Long Island", "Staten Island", "Costa Rica", "Puerto Rico",
 "Abu Dhabi", "Tel Aviv", "Salt Lake", "Kansas City", "Mexico City", "Cape Town",
 "Buenos Aires", "Santa Monica", "Santa Fe", "Santa Barbara", "Palm Beach", "Fort Worth",
 "St. Louis", "St Louis", "Sri Lanka", "El Salvador", "Dominican Republic", "Czech Republic",
 "Saudi Arabia", "South Africa",
]
PLACE_TESTS = [("We Flew To %s Last Week." % p, "we flew to %s last week." % p) for p in PLACE_LIST]
PLACE_TESTS += [
 ("New feature in New York", "new feature in New York"),
 ("Long meeting on Long Island", "long meeting on Long Island"),
 ("United we stand in the United States", "united we stand in the United States"),
 ("New Ideas For New Jersey", "new ideas for New Jersey"),
 ("San Is Not A Word But San Diego Is.", "san is not a word but San Diego is."),
 ("North Of The North Pole? North Carolina.", "north of the north pole? North Carolina."),
 ("West Side, West Virginia", "west side, West Virginia"),
 ("South Beach And South Africa", "south beach and South Africa"),
 ("Salt And Salt Lake", "salt and Salt Lake"),
 ("Cape And Cape Town", "cape and Cape Town"),
 ("Fort And Fort Worth", "fort and Fort Worth"),
 ("Palm And Palm Beach", "palm and Palm Beach"),
 ("Los, Las, St And St. Elsewhere", "los, las, st and st. elsewhere"),
 ("The Island Is Nice, Rhode Island Too.", "the island is nice, Rhode Island too."),
 ("NEW YORK IS GREAT", "new york is great"),
 ("STATEN ISLAND", "staten island"),
]


# --- corner cases: unicode punctuation, possessives, apostrophe/Mc surnames, initials,
# relational cues, landmarks, months/ambiguous words
CORNER_TESTS = [
 ('"Maya"', '"Maya"'),
 ('“Maya”', '“Maya”'),
 ('‘Maya’', '‘Maya’'),
 ("Maya's", "Maya's"),
 ('Maya’s', 'Maya’s'),
 ("Patel's", "Patel's"),
 ("New York's", "New York's"),
 ('New York’s', 'New York’s'),
 ("San Francisco's", "San Francisco's"),
 ("Don't", "don't"),
 ('Don’t', 'don’t'),
 ("Can't", "can't"),
 ("Won't", "won't"),
 ("I'm", "i'm"),
 ('I’m', 'i’m'),
 ('(Priya)', '(Priya)'),
 ('—Maya', '—Maya'),
 ('[Priya]', '[Priya]'),
 ('Priya/Maya', 'Priya/Maya'),
 ('Priya…', 'Priya…'),
 ('Maya—Priya', 'Maya—Priya'),
 ('“Hey Priya”', '“hey Priya”'),
 ('(Hi Zoltan)', '(hi Zoltan)'),
 ('—Hi Zoltan', '—hi Zoltan'),
 ("O'Brien", "O'Brien"),
 ('O’Brien', 'O’Brien'),
 ("O'Connor", "O'Connor"),
 ("O'Neill", "O'Neill"),
 ('O’Neill', 'O’Neill'),
 ("O'Reilly", "O'Reilly"),
 ("D'Angelo", "D'Angelo"),
 ('McDonald', 'McDonald'),
 ('McCarthy', 'McCarthy'),
 ('McKinsey', 'McKinsey'),
 ('MacArthur', 'MacArthur'),
 ('MacBook', 'MacBook'),
 ('I.M. Pei', 'I.M. Pei'),
 ('I. M. Pei', 'I. M. Pei'),
 ('E.B. White', 'E.B. White'),
 ('F. Scott Fitzgerald', 'F. Scott Fitzgerald'),
 ('It Was I. Then We Left.', 'it was i. then we left.'),
 ('E.g. This', 'e.g. this'),
 ('Aunt May', 'Aunt May'),
 ('Uncle Bob', 'Uncle Bob'),
 ('Cousin Vinny', 'Cousin Vinny'),
 ('Coach Taylor', 'Coach Taylor'),
 ('Sen. Warren', 'Sen. Warren'),
 ('Sen Warren', 'Sen Warren'),
 ('Rep. Smith', 'Rep. Smith'),
 ('Gov. Newsom', 'Gov. Newsom'),
 ('Pres. Obama', 'Pres. Obama'),
 ('Rev. King', 'Rev. King'),
 ('Central Park', 'Central Park'),
 ('Times Square', 'Times Square'),
 ('Silicon Valley', 'Silicon Valley'),
 ('Wall Street', 'Wall Street'),
 ('Golden Gate', 'Golden Gate'),
 ('Lake Tahoe', 'Lake Tahoe'),
 ('Grand Canyon', 'Grand Canyon'),
 ('Brooklyn Bridge', 'Brooklyn Bridge'),
 ('White House', 'White House'),
 ('Fifth Avenue', 'Fifth Avenue'),
 ('Mount Fuji', 'Mount Fuji'),
 ('Mount Everest', 'Mount Everest'),
 ('Saint Laurent', 'Saint Laurent'),
 ('Louis Vuitton', 'Louis Vuitton'),
 ('Goldman Sachs', 'Goldman Sachs'),
 ('Morgan Stanley', 'Morgan Stanley'),
 ('New York Times', 'New York Times'),
 ('in May', 'in may'),
 ('on April 12', 'on april 12'),
 ('next Monday', 'next monday'),
 ('Will this work?', 'will this work?'),
 ('Mark my words', 'mark my words'),
 ('Hi May', 'hi May'),
 ('Dear April', 'dear April'),
 ('Hi Will', 'hi Will'),
 ('Dr Patel', 'Dr Patel'),
 ('New York', 'New York'),
 ('Hi Zoltan', 'hi Zoltan'),
 ('Sushi Was Great', 'sushi was great'),
 ('OMG MAYA', 'omg maya'),
 ('NYC', 'nyc'),
]

TESTS = TESTS + HONORIFIC_TESTS + PLACE_TESTS + CORNER_TESTS

if __name__ == "__main__":
    style = sys.argv[1] if len(sys.argv) > 1 else "Regular"
    font, order = make(os.path.join(HERE, "MillennialSans-%s.ttf" % style))
    ok = 0
    for src, exp in TESTS:
        got = glyphs_to_text(shape(font, order, src))
        status = "PASS" if got == exp else "FAIL"
        ok += got == exp
        print(status, "|", src, "\n     ->", got, "" if got == exp else "\n   want " + exp)
    print("%d/%d passed (%s)" % (ok, len(TESTS), style))
    # calt disabled should be identity
    print("calt off:", glyphs_to_text(shape(font, order, TESTS[0][0], {"calt": False})))
