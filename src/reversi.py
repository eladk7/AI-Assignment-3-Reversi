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

DIRECTIONS = (
    (-1, -1), (-1, 0), (-1, 1),
    (0, -1),           (0, 1),
    (1, -1),  (1, 0),  (1, 1)
)


def in_bounds(row: int, col: int) -> bool:
    return 0 <= row < BOARD_SIZE and 0 <= col < BOARD_SIZE


def get_flips(state: State, move: Move) -> list[tuple[int, int]]:
    if move is None:
        return []

    row, col = move
    board = state.board
    player = state.player
    enemy = opponent(player)

    if not in_bounds(row, col):
        return []

    if board[row][col] != EMPTY:
        return []

    flips = []

    for dr, dc in DIRECTIONS:
        r = row + dr
        c = col + dc
        captured = []

        while in_bounds(r, c) and board[r][c] == enemy:
            captured.append((r, c))
            r += dr
            c += dc

        if captured and in_bounds(r, c) and board[r][c] == player:
            flips.extend(captured)

    return flips

def legal_moves(state: State) -> list[tuple[int, int]]:
    moves = []

    for row in range(BOARD_SIZE):
        for col in range(BOARD_SIZE):
            if get_flips(state, (row, col)):
                moves.append((row, col))

    return moves

def apply_move(state: State, move: Move) -> State:
    if move is None:
        if legal_moves(state):
            raise ValueError("Cannot pass with legal moves")

        other_state = State(
            state.board,
            opponent(state.player)
        )

        if not legal_moves(other_state):
            raise ValueError("Game is already over")

        return other_state

    flips = get_flips(state, move)

    if not flips:
        raise ValueError("Illegal move")

    board = [list(row) for row in state.board]

    row, col = move
    board[row][col] = state.player

    for r, c in flips:
        board[r][c] = state.player

    return State(
        board=tuple(tuple(row) for row in board),
        player=opponent(state.player)
    )

def is_game_over(state: State) -> bool:
    if legal_moves(state):
        return False

    other_state = State(
        board=state.board,
        player=opponent(state.player)
    )

    return not legal_moves(other_state)

def winner(state: State) -> str | None:
    if not is_game_over(state):
        raise ValueError("Game is not over")

    black_count = sum(row.count(BLACK) for row in state.board)
    white_count = sum(row.count(WHITE) for row in state.board)

    if black_count > white_count:
        return BLACK

    if white_count > black_count:
        return WHITE

    return None


def count_sequences(state: State, depth: int) -> int:
    if depth == 0:
        return 1

    if is_game_over(state):
        return 0

    moves = legal_moves(state)

    if not moves:
        moves = [None]

    return sum(
        count_sequences(apply_move(state, move), depth - 1)
        for move in moves
    )
