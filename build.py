"""Build hero-to-hero similarity from MPL pro drafts.

Idea: liquipedia lists each team's picks in role order (exp, jungle, mid,
gold, roam), so "team X, season Y, slot Z" is basically one pro player.
Each player has a hero pool. Two heroes are similar if the same players
keep picking both of them.

    python3 build.py data/drafts.csv              # just run the test
    python3 build.py data/drafts.csv model.js     # test + write web/recs.js
"""
import csv, json, math, sys, random
from collections import Counter, defaultdict

def load(path):
    return list(csv.DictReader(open(path)))

def pools(rows, seasons=None):
    """(team, league, season, slot) -> Counter of heroes that player picked."""
    p = defaultdict(Counter)
    for r in rows:
        if seasons and int(r["season"]) not in seasons:
            continue
        for side in ("blue", "red"):
            for i in range(1, 6):
                # pick slot i is always the same role (exp, jungle, mid, gold, roam),
                # so (team, season, slot) is basically one player
                player = (r[f"{side}_team"], r["league"], r["season"], i)
                h = r[f"{side}_h{i}"]
                if h:
                    p[player][h] += 1
    return p

def similarity(p):
    """cosine similarity between heroes, using player pools as the 'features'.
    counts are log-squashed so one spammed hero doesn't dominate a pool."""
    vec = defaultdict(dict)
    for t, c in p.items():
        for h, n in c.items():
            vec[h][t] = 1 + math.log(n)
    norm = {h: math.sqrt(sum(v * v for v in d.values())) for h, d in vec.items()}
    heroes = sorted(vec)
    sim = {}
    for a in heroes:
        for b in heroes:
            if a < b:
                da, db = vec[a], vec[b]
                if len(da) > len(db): da, db = db, da
                dot = sum(v * db.get(t, 0) for t, v in da.items())
                s = dot / (norm[a] * norm[b])
                sim[(a, b)] = sim[(b, a)] = s
    return heroes, sim

def recommend(liked, heroes, sim, k=5):
    scores = {h: sum(sim.get((h, l), 0) for l in liked) / len(liked)
              for h in heroes if h not in liked}
    return sorted(scores, key=scores.get, reverse=True)[:k]

def evaluate(rows):
    """learn on S16-17, test on S18: take a player's S18 pool, show 3 of its
    heroes, hide one, and check if the hidden hero lands in our top 5."""
    random.seed(0)
    heroes, sim = similarity(pools(rows, {16, 17}))
    pop = Counter()
    for c in pools(rows, {16, 17}).values():
        pop.update(c.keys())
    # smarter baseline: most-picked heroes of the same role as the liked ones
    slot_pop = defaultdict(Counter)
    for (_, _, _, i), c in pools(rows, {16, 17}).items():
        slot_pop[i].update(c.keys())
    def main_slot(h):
        return max(range(1, 6), key=lambda i: slot_pop[i][h])
    hit_role = 0
    test = pools(rows, {18})
    known = set(heroes)
    hit = hit_pop = hit_rand = n = 0
    for t, c in test.items():
        pool = [h for h in c if h in known]
        if len(pool) < 4:
            continue
        for _ in range(20):
            s = random.sample(pool, 4)
            liked, hidden = s[:3], s[3]
            hit += hidden in recommend(liked, heroes, sim)
            top_pop = [h for h, _ in pop.most_common() if h not in liked][:5]
            hit_pop += hidden in top_pop
            slot = Counter(main_slot(h) for h in liked).most_common(1)[0][0]
            hit_role += hidden in [h for h, _ in slot_pop[slot].most_common() if h not in liked][:5]
            hit_rand += hidden in random.sample([h for h in heroes if h not in liked], 5)
            n += 1
    print(f"tests: {n}")
    print(f"recommender top-5 hit rate: {hit/n:.1%}")
    print(f"most-picked-heroes baseline: {hit_pop/n:.1%}")
    print(f"most-picked-in-same-role:    {hit_role/n:.1%}")
    print(f"random baseline:             {hit_rand/n:.1%}")



def export(rows, model_js, out):
    """write web/recs.js: hero list + each hero's most similar heroes (all seasons)."""
    heroes, sim = similarity(pools(rows))
    info = {h["n"]: h for h in json.loads(open(model_js).read().split("=", 1)[1].rstrip(";\n"))["heroes"]}
    data = {"games": len(rows), "heroes": [], "sim": {}}
    for name, h in sorted(info.items()):
        data["heroes"].append({"n": name, "r": h["r"], "p": h["p"], "w": h["w"]})
    for a in heroes:
        near = sorted((b for b in heroes if b != a), key=lambda b: -sim[(a, b)])
        data["sim"][a] = [[b, round(sim[(a, b)], 3)] for b in near if sim[(a, b)] > 0]
    with open(out, "w") as f:
        f.write("window.RECS = " + json.dumps(data, separators=(",", ":")) + ";\n")
    print(f"wrote {out}: {len(data['heroes'])} heroes, {len(heroes)} with pro data")


if __name__ == "__main__":
    # python3 build.py data/drafts.csv [path/to/predictor/web/model.js]
    rows = load(sys.argv[1])
    evaluate(rows)
    if len(sys.argv) > 2:
        export(rows, sys.argv[2], "web/recs.js")
