import csv
from time import perf_counter

from src.alpha_beta import AlphaBetaAgent
from src.tournament import (
    create_agent,
    generate_opening,
    timed_game,
)

SEED = 2027
DEPTH = 2
OPENINGS = 10

OPPONENTS = [
    "Random",
    "Greedy",
    "MCTS50",
]

HEURISTICS = ["disk", "custom"]

rows = []
game_id = 0
start = perf_counter()

for opponent_id, opponent in enumerate(OPPONENTS):

    for opening_id in range(1, OPENINGS + 1):

        opening_seed = (
            SEED + opponent_id * 1000 + opening_id
        )

        opening = generate_opening(opening_seed)

        for color in ("X", "O"):

            opponent_seed = (
                opening_seed * 2 + int(color == "O")
            )

            for heuristic in HEURISTICS:

                agent = AlphaBetaAgent(
                    depth=DEPTH,
                    heuristic=heuristic,
                    ordered=True,
                )

                rival = create_agent(
                    opponent, opponent_seed
                )

                if color == "X":
                    result = timed_game(
                        agent, rival, opening
                    )
                else:
                    result = timed_game(
                        rival, agent, opening
                    )

                game_id += 1

                winner = result["winner"]

                if winner == "Draw":
                    score = 0.5
                elif winner == color:
                    score = 1.0
                else:
                    score = 0.0

                prefix = color.lower()

                rows.append({
                    "game_id": game_id,
                    "heuristic": heuristic,
                    "depth": DEPTH,
                    "opponent": opponent,
                    "color": color,
                    "opening_id": opening_id,
                    "opening_seed": opening_seed,
                    "opponent_seed": opponent_seed,
                    "opening_board": "/".join(
                        "".join(r) for r in opening.board
                    ),
                    "opening_player": opening.player,
                    "winner": winner,
                    "score": score,
                    "decision_seconds": result[
                        prefix + "_time"
                    ],
                    "decisions": result[
                        prefix + "_decisions"
                    ],
                    **result,
                })

                print(
                    f"Game {game_id}/120 | "
                    f"{heuristic} vs {opponent} | "
                    f"Color={color} | Score={score}",
                    flush=True,
                )

assert len(rows) == 120

with open(
    "results/heuristic_experiment.csv",
    "w",
    newline="",
    encoding="utf-8",
) as f:
    writer = csv.DictWriter(
        f, fieldnames=list(rows[0])
    )
    writer.writeheader()
    writer.writerows(rows)

print("\nHEURISTIC COMPARISON")

for heuristic in HEURISTICS:

    for opponent in OPPONENTS + ["ALL"]:

        selected = [
            r for r in rows
            if r["heuristic"] == heuristic
            and (
                opponent == "ALL"
                or r["opponent"] == opponent
            )
        ]

        wins = sum(
            r["score"] == 1 for r in selected
        )
        draws = sum(
            r["score"] == 0.5 for r in selected
        )
        losses = sum(
            r["score"] == 0 for r in selected
        )

        score_rate = (
            sum(r["score"] for r in selected)
            / len(selected)
        )

        avg_time = (
            sum(r["decision_seconds"] for r in selected)
            / sum(r["decisions"] for r in selected)
        )

        print(
            f"{heuristic:6} vs {opponent:8} | "
            f"W={wins} D={draws} L={losses} | "
            f"Score={score_rate:.2%} | "
            f"Time={avg_time:.6f}s"
        )

print(f"\nTotal games: {game_id}")
print(f"Total seconds: {perf_counter() - start:.2f}")
print("Experiment completed successfully.")
