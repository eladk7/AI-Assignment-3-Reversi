import random

from src.reversi import State, Move, legal_moves, get_flips


class RandomAgent:

    def __init__(self, seed=None):
        self.rng = random.Random(seed)

    def choose_move(self, state: State) -> Move:
        moves = legal_moves(state)

        if not moves:
            return None

        return self.rng.choice(moves)


class GreedyAgent:

    def choose_move(self, state: State) -> Move:
        moves = legal_moves(state)

        if not moves:
            return None

        return max(
            moves,
            key=lambda move: len(get_flips(state, move))
        )
