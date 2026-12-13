from src.reversi import initial_state
from src.minimax import MinimaxAgent
from time import perf_counter

for depth in range(1, 5):
    agent = MinimaxAgent(depth=depth)

    start = perf_counter()
    move = agent.choose_move(initial_state())
    elapsed = perf_counter() - start

    print(
        f"Depth={depth} | "
        f"Move={move} | "
        f"Value={agent.root_value} | "
        f"Nodes={agent.nodes} | "
        f"Time={elapsed:.6f}s"
    )
