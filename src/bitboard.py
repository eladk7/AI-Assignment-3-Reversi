from src.reversi import State

FULL = (1 << 64) - 1
NOT_A = 0xFEFEFEFEFEFEFEFE
NOT_H = 0x7F7F7F7F7F7F7F7F


def east(b):
    return ((b & NOT_H) << 1) & FULL


def west(b):
    return (b & NOT_A) >> 1


def south(b):
    return (b << 8) & FULL


def north(b):
    return b >> 8


def southeast(b):
    return ((b & NOT_H) << 9) & FULL


def southwest(b):
    return ((b & NOT_A) << 7) & FULL


def northeast(b):
    return (b & NOT_H) >> 7


def northwest(b):
    return (b & NOT_A) >> 9


SHIFTS = (
    east, west, south, north,
    southeast, southwest,
    northeast, northwest,
)


def from_state(state):
    black = 0
    white = 0

    for r in range(8):
        for c in range(8):
            bit = 1 << (r * 8 + c)

            if state.board[r][c] == "X":
                black |= bit
            elif state.board[r][c] == "O":
                white |= bit

    return black, white


def to_state(black, white, player):
    board = []

    for r in range(8):
        row = []

        for c in range(8):
            bit = 1 << (r * 8 + c)

            if black & bit:
                row.append("X")
            elif white & bit:
                row.append("O")
            else:
                row.append("-")

        board.append(tuple(row))

    return State(tuple(board), player)


def legal_mask(player, opponent):
    empty = FULL & ~(player | opponent)
    moves = 0

    for shift in SHIFTS:
        captured = shift(player) & opponent

        for _ in range(5):
            captured |= shift(captured) & opponent

        moves |= shift(captured) & empty

    return moves


def flip_mask(player, opponent, move):
    flips = 0

    for shift in SHIFTS:
        current = shift(move) & opponent
        captured = current

        while current:
            next_bit = shift(current)

            if next_bit & player:
                flips |= captured
                break

            current = next_bit & opponent
            captured |= current

    return flips


def apply_bit_move(player, opponent, move):
    flips = flip_mask(player, opponent, move)

    return (
        player | move | flips,
        opponent & ~flips,
    )


def mask_to_moves(mask):
    moves = []

    while mask:
        bit = mask & -mask
        index = bit.bit_length() - 1

        moves.append(divmod(index, 8))
        mask ^= bit

    return moves


def fast_rollout(state, rng):
    black, white = from_state(state)
    turn = state.player

    while True:
        if turn == "X":
            p, o = black, white
        else:
            p, o = white, black

        moves = legal_mask(p, o)

        if not moves:
            if not legal_mask(o, p):
                break

            turn = "O" if turn == "X" else "X"
            continue

        index = rng.randrange(moves.bit_count())

        for _ in range(index):
            moves &= moves - 1

        move = moves & -moves

        new_p, new_o = apply_bit_move(p, o, move)

        if turn == "X":
            black, white = new_p, new_o
        else:
            white, black = new_p, new_o

        turn = "O" if turn == "X" else "X"

    black_count = black.bit_count()
    white_count = white.bit_count()

    if black_count > white_count:
        return "X"

    if white_count > black_count:
        return "O"

    return None
