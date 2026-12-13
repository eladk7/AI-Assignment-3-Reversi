import random
from statistics import mean
from time import perf_counter

from src.reversi import (
    initial_state,
    legal_moves,
    apply_move,
    is_game_over
)
from src.minimax import MinimaxAgent


def generate_positions(count=30, seed=42):
    rng = random.Random(seed)
    positions = []

    while len(positions) < count:
        state = initial_state()
        target = rng.randint(4, 50)

        for _ in range(target):
            if is_game_over(state):
                break

            moves = legal_moves(state)
            move = rng.choice(moves) if moves else None
            state = apply_move(state, move)

        if not is_game_over(state) and legal_moves(state):
            positions.append(state)

    return positions


def main():
    positions = generate_positions()

    print("MINIMAX BENCHMARK")
    print("Seed: 42")
    print("Positions:", len(positions))
    print("Heuristic: custom")

    for depth in [2, 3, 4]:
        nodes = []
        times = []
        agent = MinimaxAgent(depth=depth)

        for state in positions:
            start = perf_counter()
            agent.choose_move(state)
            times.append(perf_counter() - start)
            nodes.append(agent.nodes)

        print(f"\nDepth: {depth}")
        print(f"Average nodes: {mean(nodes):.2f}")
        print(f"Minimum nodes: {min(nodes)}")
        print(f"Maximum nodes: {max(nodes)}")
        print(f"Average time: {mean(times):.6f}s")
        print(f"Total time: {sum(times):.6f}s")


if __name__ == "__main__":
    main()
