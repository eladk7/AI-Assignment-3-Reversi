from time import perf_counter

from src.reversi import initial_state
from src.mcts import MCTSAgent, FastMCTSAgent


def statistics(agent):
    return [
        (child.move, child.visits, child.reward)
        for child in agent.root.children
    ]


def main():
    state = initial_state()

    print("MCTS OPTIMIZATION BENCHMARK")

    for iterations in (50, 200, 500):
        original = MCTSAgent(
            iterations=iterations,
            c=1.4,
            seed=42,
        )

        fast = FastMCTSAgent(
            iterations=iterations,
            c=1.4,
            seed=42,
        )

        start = perf_counter()
        original_move = original.choose_move(state)
        original_time = perf_counter() - start

        start = perf_counter()
        fast_move = fast.choose_move(state)
        fast_time = perf_counter() - start

        assert original_move == fast_move
        assert statistics(original) == statistics(fast)
        assert original.root.visits == fast.root.visits

        speedup = original_time / fast_time

        print(f"\nIterations: {iterations}")
        print(f"Original time: {original_time:.6f}s")
        print(f"Optimized time: {fast_time:.6f}s")
        print(f"Speedup: {speedup:.2f}x")
        print(f"Selected move: {fast_move}")
        print("Identical statistics: YES")
        print("Verification: OK")

    print("\nAll comparisons passed.")


if __name__ == "__main__":
    main()
