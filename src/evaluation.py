from src.reversi import (
    State,
    opponent,
    legal_moves,
    is_game_over,
    winner
)

VICTORY = 10**20
LOSS = -10**20
TIE = 0

CORNERS = ((0, 0), (0, 7), (7, 0), (7, 7))

DISK_WEIGHT = 1
MOBILITY_WEIGHT = 5
CORNER_WEIGHT = 25


def disk_difference(state: State, player: str) -> int:
    enemy = opponent(player)

    own = sum(row.count(player) for row in state.board)
    other = sum(row.count(enemy) for row in state.board)

    return own - other


def mobility_difference(state: State, player: str) -> int:
    own_state = State(state.board, player)
    enemy_state = State(state.board, opponent(player))

    return len(legal_moves(own_state)) - len(legal_moves(enemy_state))


def corner_difference(state: State, player: str) -> int:
    enemy = opponent(player)

    own = sum(
        state.board[r][c] == player
        for r, c in CORNERS
    )

    other = sum(
        state.board[r][c] == enemy
        for r, c in CORNERS
    )

    return own - other


def custom_heuristic(state: State, player: str) -> int:
    return (
        DISK_WEIGHT * disk_difference(state, player)
        + MOBILITY_WEIGHT * mobility_difference(state, player)
        + CORNER_WEIGHT * corner_difference(state, player)
    )


def value(state: State, player: str, heuristic="custom") -> int:
    if is_game_over(state):
        result = winner(state)

        if result is None:
            return TIE

        return VICTORY if result == player else LOSS

    if heuristic == "disk":
        return disk_difference(state, player)

    if heuristic == "custom":
        return custom_heuristic(state, player)

    raise ValueError("Unknown heuristic")
