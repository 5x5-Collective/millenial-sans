#!/usr/bin/env python3
"""Train a sparse L1-regularized char-n-gram logistic regression classifier
for Millennial Sans ML, quantize weights to {-3..+3}, and export model JSON."""
import csv, json, os, random, collections
import numpy as np
from sklearn.feature_extraction import DictVectorizer
from sklearn.linear_model import LogisticRegression

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
V1_NAMES_PATH = "/workspace/millennial-sans/names_raw.txt"

# Strictly held-out test words (NEVER in training set, NEVER in v2-ML whitelist!)
HELDOUT_SURNAMES_PROMPT = [
    "kowalski", "okonkwo", "takahashi", "chatterjee", "hernandez", "szymanski",
]
HELDOUT_BRANDS_PROMPT = [
    "linear", "cursor", "notion", "figma", "raycast", "vercel", "stripe", "supabase", "substack",
]
# Extra truly unseen world names (not in v1 whitelist either!)
HELDOUT_UNSEEN_NAMES = [
    "zielinski", "nakamura", "banerjee", "okafor", "petrova", "bhattacharya",
    "kaczmarek", "watanabe", "subramanian", "adeyemi", "morozova", "jankovic",
    "yamamoto", "srinivasan", "kowalczyk", "kobayashi", "deshmukh", "nwachukwu",
    "sokolova", "novakovic", "fujimoto", "krishnan", "chukwu", "volkova",
    "popovic", "dominguez", "hashimoto", "mukherjee", "balogun", "lebedeva",
    "matsumoto", "venkatesh", "smirnova", "kovacs", "wisniewski", "dabrowski",
    "kaminski", "lewandowski", "wojcik", "mazur", "krawczyk", "piotrowski",
    "grabowski", "pawlowski", "michalski", "adamczyk", "dudek", "zalewski",
    "takeda", "sato", "suzuki", "tanaka", "ito", "kato", "yoshida", "yamada",
    "sasaki", "yamaguchi", "inoue", "kimura", "hayashi", "shimizu", "yamazaki",
    "chakraborty", "sengupta", "dasgupta", "ganguly", "kulkarni", "joshi",
    "iyengar", "nair", "menon", "reddy", "patwardhan", "bhatia", "malhotra",
    "ogunleye", "akintola", "akinola", "babangida", "ibrahimovic", "djokovic",
    "markovic", "petrovic", "nikolic", "stankovic", "ivanova", "kuznetsova",
    "popova", "vasilieva", "fedorova", "mikhailova", "gutierrez", "velazquez",
    "fernandez", "rodriguez", "martinez", "gonzalez", "ramirez", "sanchez",
    "castellanos", "villanueva", "montoya", "estrada", "espinoza", "valenzuela",
]
HELDOUT_UNSEEN_BRANDS = [
    "retool", "posthog", "turso", "clerk", "resend", "sentry", "datadog",
    "loom", "miro", "airtable", "zapier", "twilio", "plaid", "brex",
    "ramp", "mercury", "deel", "rippling", "gusto", "coda",
]
HELDOUT_ORDINARY_WORDS = [
    "literally", "meeting", "tomorrow", "monday", "honestly", "everyone",
    "regression", "actually", "probably", "definitely", "basically", "seriously",
    "apparently", "obviously", "suddenly", "finally", "usually", "normally",
    "something", "everything", "nothing", "anything", "someone", "anyone",
    "working", "running", "building", "shipping", "testing", "looking",
    "thinking", "talking", "waiting", "feeling", "starting", "finishing",
    "morning", "evening", "afternoon", "weekend", "yesterday", "tonight",
    "because", "however", "although", "whether", "without", "between",
    "through", "against", "during", "before", "after", "around",
    "problem", "question", "answer", "update", "project", "feature",
    "system", "service", "process", "product", "company", "customer",
    "blinking", "pattern", "faded", "happened", "cannot", "believe",
    "please", "thanks", "sorry", "maybe", "never", "always",
]

ALL_HELDOUT = set(
    HELDOUT_SURNAMES_PROMPT
    + HELDOUT_BRANDS_PROMPT
    + HELDOUT_UNSEEN_NAMES
    + HELDOUT_UNSEEN_BRANDS
    + HELDOUT_ORDINARY_WORDS
)

def parse_wnut(path):
    pos, neg = collections.Counter(), collections.Counter()
    for line in open(path, encoding="utf-8", errors="ignore"):
        line = line.strip()
        if not line:
            continue
        parts = line.split("\t")
        if len(parts) < 2:
            continue
        tok, tag = parts[0], parts[-1]
        if tok.isascii() and tok.isalpha() and len(tok) >= 3 and tok[0].isupper() and tok[1:].islower():
            w = tok.lower()
            if tag != "O":
                pos[w] += 1
            else:
                neg[w] += 1
    return pos, neg

def extract_features(word):
    """Extract features matching our exact OpenType GSUB lookups."""
    w = word.lower()
    feats = {}
    L = len(w)
    if L >= 2:
        feats[f"pre2:{w[:2]}"] = 1
    if L >= 3:
        feats[f"pre3:{w[:3]}"] = 1
        feats[f"suf2:{w[-2:]}"] = 1
    if L >= 4:
        feats[f"pre4:{w[:4]}"] = 1
        feats[f"suf3:{w[-3:]}"] = 1
    if L >= 5:
        feats[f"suf4:{w[-4:]}"] = 1
    # Internal 2-grams at offsets 1..6 (not touching index 0)
    for p in range(1, min(L - 1, 7)):
        k = f"int2:{w[p:p+2]}"
        feats[k] = feats.get(k, 0) + 1
    # Internal 3-grams at offsets 1..5
    for p in range(1, min(L - 2, 6)):
        k = f"int3:{w[p:p+3]}"
        feats[k] = feats.get(k, 0) + 1
    return feats

def load_data():
    wnut_tr_pos, wnut_tr_neg = parse_wnut(os.path.join(DATA, "wnut17train.conll"))
    wnut_dv_pos, wnut_dv_neg = parse_wnut(os.path.join(DATA, "wnut17dev.conll"))
    wnut_te_pos, wnut_te_neg = parse_wnut(os.path.join(DATA, "wnut17test.conll"))

    # Add W-NUT test-only words to held-out exclusion so W-NUT test is also strictly unseen!
    wnut_train_vocab = set(wnut_tr_pos) | set(wnut_tr_neg) | set(wnut_dv_pos) | set(wnut_dv_neg)
    wnut_test_only = (set(wnut_te_pos) | set(wnut_te_neg)) - wnut_train_vocab
    excluded = ALL_HELDOUT | wnut_test_only

    g10k = [
        w.strip().lower()
        for w in open(os.path.join(DATA, "google_10k.txt"))
        if w.strip().isascii() and w.strip().isalpha() and len(w.strip()) >= 3
    ]
    g10k_set = set(g10k)

    wsur = set(
        w.strip().lower()
        for w in open(os.path.join(DATA, "world_surnames.txt"), errors="ignore")
        if w.strip().isascii() and w.strip().isalpha() and 3 <= len(w.strip()) <= 14
    )
    wfir = set(
        w.strip().lower()
        for w in open(os.path.join(DATA, "world_firstnames.txt"), errors="ignore")
        if w.strip().isascii() and w.strip().isalpha() and 3 <= len(w.strip()) <= 14
    )
    csur = set()
    with open(os.path.join(DATA, "census_surnames.csv")) as f:
        for i, row in enumerate(csv.DictReader(f)):
            if i >= 25000:
                break
            n = row["name"].strip().lower()
            if n.isascii() and n.isalpha() and 3 <= len(n) <= 14:
                csur.add(n)

    # Pure English words (in google 10k, not predominantly a name in W-NUT)
    wnut_pos_all = set(wnut_tr_pos) | set(wnut_dv_pos)
    wnut_neg_all = set(wnut_tr_neg) | set(wnut_dv_neg)

    # Remove obvious proper nouns from g10k by excluding top world first/last names that are in v1_names
    v1_names = set()
    for line in open(V1_NAMES_PATH):
        line = line.strip()
        if not line or line.startswith("#"): continue
        for w in line.split():
            if w.isascii() and w.isalpha() and len(w) > 1 and w[0].isupper() and w[1:].islower():
                v1_names.add(w.lower())

    neg_words = ((g10k_set - v1_names - wnut_pos_all) | (wnut_neg_all - wnut_pos_all)) - excluded
    pos_words = (((wsur | wfir | csur) - g10k_set) | (wnut_pos_all - g10k_set)) - excluded

    # Sample balanced training set (up to 15,000 pos, all ~8,000 neg, weighted)
    rng = random.Random(42)
    pos_list = sorted(pos_words)
    rng.shuffle(pos_list)
    pos_sample = pos_list[:18000]
    neg_list = sorted(neg_words)

    stats = {
        "wnut_train_pos": len(wnut_tr_pos),
        "wnut_train_neg": len(wnut_tr_neg),
        "wnut_dev_pos": len(wnut_dv_pos),
        "wnut_dev_neg": len(wnut_dv_neg),
        "wnut_test_pos": len(wnut_te_pos),
        "wnut_test_neg": len(wnut_te_neg),
        "wnut_test_only_excluded": len(wnut_test_only),
        "train_pos": len(pos_sample),
        "train_neg": len(neg_list),
        "excluded_total": len(excluded),
    }
    return pos_sample, neg_list, wnut_te_pos, wnut_te_neg, wnut_test_only, stats

def sim_fst(word, weights, init_state=3, threshold=6, max_state=10):
    """Exact simulation of the OpenType GSUB clamped integer FST."""
    w = word.lower()
    L = len(w)
    s = init_state
    def step(key):
        nonlocal s
        d = weights.get(key, 0)
        if d:
            s = max(0, min(max_state, s + d))
    if L >= 2: step(f"pre2:{w[:2]}")
    if L >= 3: step(f"pre3:{w[:3]}")
    if L >= 4: step(f"pre4:{w[:4]}")
    if L >= 3: step(f"suf2:{w[-2:]}")
    if L >= 4: step(f"suf3:{w[-3:]}")
    if L >= 5: step(f"suf4:{w[-4:]}")
    for p in range(1, min(L - 1, 7)):
        step(f"int2:{w[p:p+2]}")
    for p in range(1, min(L - 2, 6)):
        step(f"int3:{w[p:p+3]}")
    return s, s >= threshold

def main():
    pos_sample, neg_list, wnut_te_pos, wnut_te_neg, wnut_test_only, stats = load_data()
    print("Dataset stats:", json.dumps(stats, indent=2))

    words = pos_sample + neg_list
    y = np.array([1] * len(pos_sample) + [0] * len(neg_list))
    X_dicts = [extract_features(w) for w in words]

    vec = DictVectorizer(sparse=True)
    X = vec.fit_transform(X_dicts)
    X.indices = X.indices.astype(np.int32)
    X.indptr = X.indptr.astype(np.int32)
    print(f"Total raw features: {X.shape[1]}, samples: {X.shape[0]}")

    # Train sparse L1 logistic regression; tune C so ~350-550 features survive
    # Use class_weight={0: 2.0, 1: 1.0} to keep ordinary-word false positive rate very low!
    clf = LogisticRegression(
        l1_ratio=1.0, solver="newton-cd", alpha=12.5,
        class_weight={0: 2.2, 1: 1.0}, max_iter=500, random_state=42
    )
    clf.fit(X, y)
    coefs = clf.coef_[0]
    names = vec.get_feature_names_out()
    nz_idx = np.where(np.abs(coefs) > 1e-4)[0]
    print(f"Non-zero L1 features: {len(nz_idx)}, intercept={clf.intercept_[0]:.3f}")

    # Quantize top features to {-3, -2, -1, +1, +2, +3}
    # Sort by |coef| descending, keep top ~420 features so GSUB stays compact & fast
    order = nz_idx[np.argsort(-np.abs(coefs[nz_idx]))]
    top_idx = order[:420]
    max_abs = np.percentile(np.abs(coefs[top_idx]), 97)
    scale = 3.0 / max(max_abs, 1e-6)

    q_weights = {}
    group_counts = collections.Counter()
    for idx in top_idx:
        c = coefs[idx]
        q = int(np.clip(np.round(c * scale), -3, 3))
        if q == 0:
            q = 1 if c > 0 else -1
        fname = str(names[idx])
        q_weights[fname] = q
        group_counts[fname.split(":")[0]] += 1

    print(f"Quantized features kept: {len(q_weights)}")
    print("By group:", dict(group_counts))

    # Show top positive and negative features
    sorted_q = sorted(top_idx, key=lambda i: coefs[i])
    print("Top 15 negative (ordinary English):", [(str(names[i]), round(float(coefs[i]), 2), q_weights[str(names[i])]) for i in sorted_q[:15]])
    print("Top 15 positive (proper name):", [(str(names[i]), round(float(coefs[i]), 2), q_weights[str(names[i])]) for i in sorted_q[-15:][::-1]])

    # Evaluate Python FST simulator on held-out sets across init_state / threshold
    for thresh in [5, 6, 7]:
        prompt_hits = sum(sim_fst(w, q_weights, init_state=3, threshold=thresh)[1] for w in HELDOUT_SURNAMES_PROMPT)
        unseen_hits = sum(sim_fst(w, q_weights, init_state=3, threshold=thresh)[1] for w in HELDOUT_UNSEEN_NAMES)
        ord_fp = sum(sim_fst(w, q_weights, init_state=3, threshold=thresh)[1] for w in HELDOUT_ORDINARY_WORDS)
        mid_brand = sum(sim_fst(w, q_weights, init_state=8, threshold=thresh)[1] for w in HELDOUT_BRANDS_PROMPT)
        sent_brand_lc = sum(not sim_fst(w, q_weights, init_state=3, threshold=thresh)[1] for w in HELDOUT_BRANDS_PROMPT)
        print(
            f"thresh={thresh} | prompt_surnames={prompt_hits}/{len(HELDOUT_SURNAMES_PROMPT)} "
            f"| unseen_names={unseen_hits}/{len(HELDOUT_UNSEEN_NAMES)} ({100*unseen_hits/len(HELDOUT_UNSEEN_NAMES):.1f}%) "
            f"| ord_FP={ord_fp}/{len(HELDOUT_ORDINARY_WORDS)} ({100*ord_fp/len(HELDOUT_ORDINARY_WORDS):.1f}%) "
            f"| mid_brands={mid_brand}/{len(HELDOUT_BRANDS_PROMPT)} | sent_init_brand_lc={sent_brand_lc}/{len(HELDOUT_BRANDS_PROMPT)}"
        )

    # Print individual scores on prompt surnames & brands
    print("\nPrompt surnames (init=3):")
    for w in HELDOUT_SURNAMES_PROMPT:
        s, keep = sim_fst(w, q_weights, init_state=3, threshold=6)
        print(f"  {w:12s} -> s={s:2d} keep={keep}")
    print("Prompt brands (init=3 vs init=8):")
    for w in HELDOUT_BRANDS_PROMPT:
        s3, k3 = sim_fst(w, q_weights, init_state=3, threshold=6)
        s8, k8 = sim_fst(w, q_weights, init_state=8, threshold=6)
        print(f"  {w:12s} -> sent_init: s={s3:2d} ({'KEEP' if k3 else 'lc  '}) | mid_sent: s={s8:2d} ({'KEEP' if k8 else 'lc  '})")

    out = {
        "stats": stats,
        "quantized_weights": q_weights,
        "group_counts": dict(group_counts),
        "init_sentence": 3,
        "init_midsentence": 8,
        "threshold": 6,
        "max_state": 10,
        "heldout": {
            "prompt_surnames": HELDOUT_SURNAMES_PROMPT,
            "prompt_brands": HELDOUT_BRANDS_PROMPT,
            "unseen_names": HELDOUT_UNSEEN_NAMES,
            "unseen_brands": HELDOUT_UNSEEN_BRANDS,
            "ordinary_words": HELDOUT_ORDINARY_WORDS,
        },
    }
    with open(os.path.join(HERE, "model.json"), "w") as f:
        json.dump(out, f, indent=2)
    print("Saved model.json")

if __name__ == "__main__":
    main()
