from time import perf_counter

from src.reversi import initial_state
from src.mcts import MCTSAgent


def main():
    state = initial_state()

    for iterations in (50, 200, 500):
        agent = MCTSAgent(
            iterations=iterations,
            c=1.4,
            seed=42,
        )

        start = perf_counter()
        move = agent.choose_move(state)
        elapsed = perf_counter() - start

        print(f"\nMCTS - {iterations} iterations")
        print(f"Selected move: {move}")
        print(f"Root visits: {agent.root.visits}")
        print(f"Time: {elapsed:.6f}s")

        print("\nRoot children:")

        for child in agent.root.children:
            rate = child.reward / child.visits

            print(
                f"Move: {child.move} | "
                f"Visits: {child.visits} | "
                f"Reward: {child.reward:.1f} | "
                f"Average reward: {rate:.4f} | "
                f"UCT: {child.uct(agent.c):.4f}"
            )

        total = sum(
            child.visits
            for child in agent.root.children
        )

        assert total == iterations
        assert agent.root.visits == iterations

        print(f"Total child visits: {total}")
        print("Verification: OK")


if __name__ == "__main__":
    main()
