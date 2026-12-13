from dataclasses import dataclass

EMPTY = "-"
BLACK = "X"
WHITE = "O"
BOARD_SIZE = 8

Board = tuple[tuple[str, ...], ...]
Move = tuple[int, int] | None


@dataclass(frozen=True)
class State:
    board: Board
    player: str


def initial_state() -> State:
    board = [
        [EMPTY] * BOARD_SIZE
        for _ in range(BOARD_SIZE)
    ]

    board[3][3] = WHITE
    board[4][4] = WHITE
    board[3][4] = BLACK
    board[4][3] = BLACK

    return State(
        board=tuple(tuple(row) for row in board),
        player=BLACK
    )


def opponent(player: str) -> str:
    return WHITE if player == BLACK else BLACK


if __name__ == "__main__":
    state = initial_state()

    for row in state.board:
        print(" ".join(row))

    print("Current player:", state.player)
