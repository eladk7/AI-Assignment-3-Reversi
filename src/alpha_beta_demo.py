from time import perf_counter

from src.reversi import initial_state
from src.minimax import MinimaxAgent
from src.alpha_beta import AlphaBetaAgent

state = initial_state()

for depth in [2, 3, 4]:
    print(f"\nDEPTH {depth}")

    agents = [
        ("Minimax", MinimaxAgent(depth=depth)),
        ("AlphaBeta", AlphaBetaAgent(depth=depth)),
        ("AlphaBeta Ordered", AlphaBetaAgent(
            depth=depth, ordered=True
        ))
    ]

    for name, agent in agents:
        start = perf_counter()
        move = agent.choose_move(state)
        elapsed = perf_counter() - start

        print(
            f"{name:18} | "
            f"Move={move} | "
            f"Value={agent.root_value} | "
            f"Nodes={agent.nodes} | "
            f"Cutoffs={getattr(agent, 'cutoffs', 0)} | "
            f"Time={elapsed:.6f}s"
        )

    assert len({
        agent.root_value for _, agent in agents
    }) == 1

    print("Root values match: OK")
