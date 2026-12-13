import csv
from time import perf_counter

from src.mcts import FastMCTSAgent
from src.tournament import (
    create_agent,
    generate_opening,
    timed_game,
)

SEED = 2028
ITERATIONS = 200
OPENINGS = 5

C_VALUES = [0.5, 1.4, 2.0]
OPPONENTS = ["AlphaBeta2", "MCTS50"]

TOTAL = len(C_VALUES) * len(OPPONENTS) * OPENINGS * 2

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

            agent_seed = (
                opening_seed * 4 + int(color == "O")
            )
            opponent_seed = agent_seed + 2

            for c in C_VALUES:

                agent = FastMCTSAgent(
                    iterations=ITERATIONS,
                    c=c,
                    seed=agent_seed,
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
                    "c": c,
                    "iterations": ITERATIONS,
                    "opponent": opponent,
                    "color": color,
                    "opening_id": opening_id,
                    "opening_seed": opening_seed,
                    "agent_seed": agent_seed,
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
                    f"Game {game_id}/{TOTAL} | "
                    f"c={c} vs {opponent} | "
                    f"Color={color} | Score={score}",
                    flush=True,
                )

assert len(rows) == TOTAL

with open(
    "results/exploration_experiment.csv",
    "w",
    newline="",
    encoding="utf-8",
) as f:
    writer = csv.DictWriter(
        f, fieldnames=list(rows[0])
    )
    writer.writeheader()
    writer.writerows(rows)

print("\nEXPLORATION COMPARISON")

for c in C_VALUES:

    for opponent in OPPONENTS + ["ALL"]:

        selected = [
            r for r in rows
            if r["c"] == c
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
            f"c={c:.1f} vs {opponent:10} | "
            f"W={wins} D={draws} L={losses} | "
            f"Score={score_rate:.2%} | "
            f"Time={avg_time:.6f}s"
        )

print(f"\nTotal games: {game_id}")
print(f"Total seconds: {perf_counter() - start:.2f}")
print("Experiment completed successfully.")
