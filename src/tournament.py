import argparse
import csv
import random
from itertools import combinations
from pathlib import Path
from time import perf_counter

from src.reversi import (
    initial_state,
    legal_moves,
    apply_move,
    is_game_over,
    winner,
)

from src.agents import RandomAgent, GreedyAgent
from src.minimax import MinimaxAgent
from src.alpha_beta import AlphaBetaAgent
from src.mcts import FastMCTSAgent


SEED = 42

AGENTS = [
    "Random",
    "Greedy",
    "Minimax2",
    "AlphaBeta2",
    "AlphaBeta4",
    "MCTS50",
    "MCTS200",
    "MCTS500",
]


def create_agent(name, seed):
    if name == "Random":
        return RandomAgent(seed=seed)

    if name == "Greedy":
        return GreedyAgent()

    if name == "Minimax2":
        return MinimaxAgent(
            depth=2,
            heuristic="custom",
        )

    if name in ("AlphaBeta2", "AlphaBeta4"):
        return AlphaBetaAgent(
            depth=int(name[-1]),
            heuristic="custom",
            ordered=True,
        )

    if name.startswith("MCTS"):
        return FastMCTSAgent(
            iterations=int(name[4:]),
            c=1.4,
            seed=seed,
        )

    raise ValueError(name)


def generate_opening(seed):
    rng = random.Random(seed)
    state = initial_state()

    for _ in range(4):
        moves = legal_moves(state)
        state = apply_move(
            state, rng.choice(moves)
        )

    return state


def timed_game(agent_x, agent_o, state):
    agents = {
        "X": agent_x,
        "O": agent_o,
    }

    times = {"X": 0.0, "O": 0.0}
    decisions = {"X": 0, "O": 0}
    passes = {"X": 0, "O": 0}

    while not is_game_over(state):
        player = state.player
        moves = legal_moves(state)

        if not moves:
            passes[player] += 1
            state = apply_move(state, None)
            continue

        start = perf_counter()
        move = agents[player].choose_move(state)
        elapsed = perf_counter() - start

        times[player] += elapsed
        decisions[player] += 1

        if move not in moves:
            raise ValueError(
                f"Illegal move: {move}"
            )

        state = apply_move(state, move)

    result = winner(state)

    return {
        "winner": result if result in ("X", "O") else "Draw",
        "x_time": times["X"],
        "o_time": times["O"],
        "x_decisions": decisions["X"],
        "o_decisions": decisions["O"],
        "x_passes": passes["X"],
        "o_passes": passes["O"],
    }


def run_tournament(smoke=False):
    opening_count = 1 if smoke else 10
    total = 28 * opening_count * 2

    mode = "smoke" if smoke else "full"

    Path("results").mkdir(exist_ok=True)
    output = Path(
        f"results/tournament_{mode}.csv"
    )

    fields = [
        "game_id",
        "pair_id",
        "opening_id",
        "opening_seed",
        "opening_board",
        "opening_player",
        "x_agent",
        "o_agent",
        "x_seed",
        "o_seed",
        "winner",
        "x_time",
        "o_time",
        "x_decisions",
        "o_decisions",
        "x_passes",
        "o_passes",
        "game_seconds",
    ]

    game_id = 0
    tournament_start = perf_counter()

    print(f"TOURNAMENT: {mode.upper()}")
    print(f"Total games: {total}")
    print(f"Seed: {SEED}")

    with output.open(
        "w", newline="", encoding="utf-8"
    ) as file:

        writer = csv.DictWriter(
            file, fieldnames=fields
        )

        writer.writeheader()

        for pair_id, (a, b) in enumerate(
            combinations(AGENTS, 2), start=1
        ):
            print(f"\nPAIR {pair_id}/28: {a} vs {b}")

            for opening_id in range(
                1, opening_count + 1
            ):
                opening_seed = (
                    SEED + pair_id * 1000 + opening_id
                )

                opening = generate_opening(
                    opening_seed
                )

                for x_name, o_name in (
                    (a, b), (b, a)
                ):
                    game_id += 1

                    x_seed = SEED + game_id * 2
                    o_seed = x_seed + 1

                    agent_x = create_agent(
                        x_name, x_seed
                    )

                    agent_o = create_agent(
                        o_name, o_seed
                    )

                    start = perf_counter()

                    result = timed_game(
                        agent_x, agent_o, opening
                    )

                    game_seconds = (
                        perf_counter() - start
                    )

                    row = {
                        "game_id": game_id,
                        "pair_id": pair_id,
                        "opening_id": opening_id,
                        "opening_seed": opening_seed,
                        "opening_board": "/".join(
                            "".join(r)
                            for r in opening.board
                        ),
                        "opening_player": opening.player,
                        "x_agent": x_name,
                        "o_agent": o_name,
                        "x_seed": x_seed,
                        "o_seed": o_seed,
                        "game_seconds": game_seconds,
                        **result,
                    }

                    writer.writerow(row)
                    file.flush()

                    elapsed = (
                        perf_counter()
                        - tournament_start
                    )

                    remaining = (
                        elapsed / game_id
                        * (total - game_id)
                    )

                    print(
                        f"Game {game_id}/{total} | "
                        f"X={x_name} | O={o_name} | "
                        f"Winner={result['winner']} | "
                        f"Time={game_seconds:.2f}s | "
                        f"ETA={remaining / 60:.1f} min",
                        flush=True,
                    )

    elapsed = perf_counter() - tournament_start

    print("\nTOURNAMENT COMPLETED")
    print(f"Games: {game_id}")
    print(f"Total seconds: {elapsed:.2f}")
    print(f"Total minutes: {elapsed / 60:.2f}")
    print(f"Saved: {output}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--smoke", action="store_true"
    )

    args = parser.parse_args()
    run_tournament(smoke=args.smoke)
