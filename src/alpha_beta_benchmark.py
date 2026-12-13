import csv
from statistics import mean
from time import perf_counter

from src.reversi import legal_moves, apply_move
from src.minimax import MinimaxAgent
from src.alpha_beta import AlphaBetaAgent
from src.minimax_benchmark import generate_positions


def main():
    positions = generate_positions(count=30, seed=42)
    records = []

    print("ALPHA-BETA BENCHMARK", flush=True)
    print("Positions: 30 | Seed: 42 | Heuristic: custom")

    for depth in [2, 3, 4]:
        print(f"\nDEPTH {depth}", flush=True)

        agents = [
            ("Minimax", MinimaxAgent(depth=depth)),
            ("AlphaBeta", AlphaBetaAgent(depth=depth)),
            ("AlphaBetaOrdered", AlphaBetaAgent(
                depth=depth, ordered=True
            ))
        ]

        for index, state in enumerate(positions, 1):
            scores = []

            for name, agent in agents:
                start = perf_counter()
                move = agent.choose_move(state)
                elapsed = perf_counter() - start

                assert move in legal_moves(state)

                scores.append(agent.root_value)

                records.append({
                    "position": index,
                    "depth": depth,
                    "algorithm": name,
                    "move": move,
                    "value": agent.root_value,
                    "nodes": agent.nodes,
                    "cutoffs": getattr(agent, "cutoffs", 0),
                    "seconds": elapsed
                })

            assert len(set(scores)) == 1, (
                f"Value mismatch: depth={depth}, position={index}"
            )

            for name, agent in agents[1:]:
                move = next(
                    r["move"] for r in reversed(records)
                    if r["algorithm"] == name
                )
                verifier = MinimaxAgent(depth=depth)
                score, _ = verifier._search(
                    apply_move(state, move),
                    depth - 1,
                    state.player
                )
                assert score == agent.root_value

            print(
                f"Position {index}/30: OK",
                flush=True
            )

        baseline = mean(
            r["nodes"] for r in records
            if r["depth"] == depth
            and r["algorithm"] == "Minimax"
        )

        for name, _ in agents:
            rows = [
                r for r in records
                if r["depth"] == depth
                and r["algorithm"] == name
            ]

            avg_nodes = mean(r["nodes"] for r in rows)
            avg_time = mean(r["seconds"] for r in rows)
            reduction = 100 * (1 - avg_nodes / baseline)

            print(f"\n{name}")
            print(f"Average nodes: {avg_nodes:.2f}")
            print(f"Average time: {avg_time:.6f}s")
            print(f"Node reduction: {reduction:.2f}%")
            print(f"Average cutoffs: {mean(r['cutoffs'] for r in rows):.2f}")

    with open(
        "results/alpha_beta_benchmark.csv",
        "w",
        newline="",
        encoding="utf-8"
    ) as file:
        writer = csv.DictWriter(
            file, fieldnames=list(records[0])
        )
        writer.writeheader()
        writer.writerows(records)

    print("\nAll root values and selected moves verified.")
    print(f"Saved {len(records)} benchmark records.")


if __name__ == "__main__":
    main()
