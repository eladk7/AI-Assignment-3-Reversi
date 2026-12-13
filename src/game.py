from src.reversi import (
    State,
    initial_state,
    legal_moves,
    apply_move,
    is_game_over,
    winner
)


def play_game(agent_x, agent_o, start_state=None):
    state = (
        initial_state()
        if start_state is None
        else start_state
    )

    while not is_game_over(state):
        moves = legal_moves(state)

        if not moves:
            state = apply_move(state, None)
            continue

        agent = agent_x if state.player == "X" else agent_o

        agent_state = State(
            board=tuple(tuple(row) for row in state.board),
            player=state.player
        )

        move = agent.choose_move(agent_state)

        if move not in moves:
            raise ValueError(
                f"Agent returned illegal move: {move}"
            )

        state = apply_move(state, move)

    return winner(state)
