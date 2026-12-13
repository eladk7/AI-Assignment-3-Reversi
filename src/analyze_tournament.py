import csv
import random
from statistics import mean, stdev
from itertools import combinations
from src.elo import update_ratings
from src.tournament import AGENTS

with open("results/tournament_full.csv", encoding="utf-8-sig") as f:
    games = list(csv.DictReader(f))

assert len(games) == 560
assert len({g["game_id"] for g in games}) == 560
assert all(g["winner"] in ("X", "O", "Draw") for g in games)

pairs = []

for a, b in combinations(AGENTS, 2):
    matched = [
        g for g in games
        if {g["x_agent"], g["o_agent"]} == {a, b}
    ]

    assert len(matched) == 20

    for i in range(1, 11):
        opening = [
            g for g in matched
            if int(g["opening_id"]) == i
        ]

        assert len(opening) == 2
        g1, g2 = opening
        assert g1["x_agent"] == g2["o_agent"]
        assert g1["o_agent"] == g2["x_agent"]
        assert g1["opening_board"] == g2["opening_board"]
        assert g1["opening_player"] == g2["opening_player"]

    wins = {a: 0, b: 0}
    draws = 0
    times = {a: 0.0, b: 0.0}
    decisions = {a: 0, b: 0}
    passes = {a: 0, b: 0}

    for g in matched:
        if g["winner"] == "Draw":
            draws += 1
        else:
            wins[g[g["winner"].lower() + "_agent"]] += 1

        for p in ("x", "o"):
            name = g[p + "_agent"]
            times[name] += float(g[p + "_time"])
            decisions[name] += int(g[p + "_decisions"])
            passes[name] += int(g[p + "_passes"])

    pairs.append({
        "agent_a": a,
        "agent_b": b,
        "a_wins": wins[a],
        "draws": draws,
        "b_wins": wins[b],
        "a_mean_seconds": times[a] / decisions[a],
        "b_mean_seconds": times[b] / decisions[b],
        "a_passes": passes[a],
        "b_passes": passes[b],
    })

print("Tournament validation: OK")
print("560 games, 28 pairs, 20 games per pair")

rng = random.Random(2026)
samples = {a: [] for a in AGENTS}

for i in range(10):
    shuffled = games.copy()
    rng.shuffle(shuffled)

    ratings = {a: 1500.0 for a in AGENTS}

    for g in shuffled:
        x, o = g["x_agent"], g["o_agent"]
        score = {"X": 1.0, "O": 0.0, "Draw": 0.5}[g["winner"]]

        ratings[x], ratings[o] = update_ratings(
            ratings[x], ratings[o], score
        )

    assert abs(sum(ratings.values()) - 12000) < 0.000001

    for a in AGENTS:
        samples[a].append(ratings[a])

    print(f"Shuffle {i + 1}/10: OK")

rows = []

for a in AGENTS:
    wins = draws = losses = 0
    seconds = 0.0
    decisions = passes = 0

    for g in games:
        if g["x_agent"] == a:
            p = "x"
        elif g["o_agent"] == a:
            p = "o"
        else:
            continue

        if g["winner"] == "Draw":
            draws += 1
        elif g["winner"] == p.upper():
            wins += 1
        else:
            losses += 1

        seconds += float(g[p + "_time"])
        decisions += int(g[p + "_decisions"])
        passes += int(g[p + "_passes"])

    assert wins + draws + losses == 140

    rows.append({
        "agent": a,
        "games": 140,
        "wins": wins,
        "draws": draws,
        "losses": losses,
        "win_rate": wins / 140,
        "score_rate": (wins + 0.5 * draws) / 140,
        "mean_elo": mean(samples[a]),
        "elo_std": stdev(samples[a]),
        "decision_seconds": seconds / decisions,
        "decisions": decisions,
        "forced_passes": passes,
    })

rows.sort(key=lambda r: r["mean_elo"], reverse=True)

print("\nFINAL ELO RANKING")

for i, r in enumerate(rows, 1):
    print(
        f"{i}. {r['agent']:12} "
        f"Elo={r['mean_elo']:.2f} "
        f"SD={r['elo_std']:.2f} "
        f"W={r['wins']} D={r['draws']} L={r['losses']} "
        f"Time={r['decision_seconds']:.6f}s"
    )

print("\nPAIRWISE RESULTS")

for r in pairs:
    print(
        f"{r['agent_a']} vs {r['agent_b']}: "
        f"{r['a_wins']}-{r['draws']}-{r['b_wins']}"
    )

def save_csv(path, data):
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(data[0]))
        writer.writeheader()
        writer.writerows(data)

save_csv("results/elo_summary_full.csv", rows)
save_csv("results/pairwise_full.csv", pairs)

save_csv(
    "results/elo_shuffles_full.csv",
    [
        {
            "agent": a,
            **{f"shuffle_{i+1}": v for i, v in enumerate(samples[a])}
        }
        for a in AGENTS
    ]
)

elo = {r["agent"]: r["mean_elo"] for r in rows}
difference = elo["AlphaBeta4"] - elo["AlphaBeta2"]

print(f"\nAlphaBeta Elo difference: {difference:.2f}")
print(f"Difference per depth: {difference / 2:.2f}")
print("All analysis files saved.")
