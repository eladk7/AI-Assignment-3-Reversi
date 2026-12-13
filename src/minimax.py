from src.reversi import (
    State,
    Move,
    legal_moves,
    apply_move,
    apply_move,
    is_game_over
)

from src.evaluation import value, VICTORY, LOSS


class MinimaxAgent:

    def __init__(self, depth=2, heuristic="custom"):
        if depth < 1:
            raise ValueError("Depth must be at least 1")

        self.depth = depth
        self.heuristic = heuristic
        self.nodes = 0
        self.root_value = None

    def choose_move(self, state: State) -> Move:
        self.nodes = 0

        self.root_value, move = self._search(
            state,
            self.depth,
            state.player
        )

        return move

    def _search(self, state, depth, player):
        self.nodes += 1

        if depth == 0 or is_game_over(state):
            return value(state, player, self.heuristic), None

        moves = legal_moves(state)

        if not moves:
            moves = [None]

        maximizing = state.player == player

        best_value = LOSS - 1 if maximizing else VICTORY + 1
        best_move = None

        for move in moves:
            child = apply_move(state, move)

            score, _ = self._search(
                child,
                depth - 1,
                player
            )

            if maximizing and score > best_value:
                best_value = score
                best_move = move

            elif not maximizing and score < best_value:
                best_value = score
                best_move = move

        return best_value, best_move

