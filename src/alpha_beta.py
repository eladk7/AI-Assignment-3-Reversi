from src.reversi import (
    State,
    Move,
    legal_moves,
    apply_move,
    is_game_over
)

from src.evaluation import value, VICTORY, LOSS


class AlphaBetaAgent:

    def __init__(self, depth=2, heuristic="custom", ordered=False):
        if depth < 1:
            raise ValueError("Depth must be at least 1")

        self.depth = depth
        self.heuristic = heuristic
        self.ordered = ordered
        self.nodes = 0
        self.cutoffs = 0
        self.root_value = None

    def choose_move(self, state: State) -> Move:
        self.nodes = 0
        self.cutoffs = 0

        self.root_value, move = self._search(
            state,
            self.depth,
            state.player,
            LOSS - 1,
            VICTORY + 1
        )

        return move

    def _search(self, state, depth, player, alpha, beta):
        self.nodes += 1

        if depth == 0 or is_game_over(state):
            return value(state, player, self.heuristic), None

        moves = legal_moves(state)

        if not moves:
            moves = [None]

        elif self.ordered:
            corners = {(0, 0), (0, 7), (7, 0), (7, 7)}

            moves = sorted(
                moves,
                key=lambda move: (move not in corners, move)
            )

        maximizing = state.player == player

        best_value = LOSS - 1 if maximizing else VICTORY + 1
        best_move = None

        for move in moves:
            child = apply_move(state, move)

            score, _ = self._search(
                child,
                depth - 1,
                player,
                alpha,
                beta
            )

            if maximizing:
                if score > best_value:
                    best_value = score
                    best_move = move

                alpha = max(alpha, best_value)

            else:
                if score < best_value:
                    best_value = score
                    best_move = move

                beta = min(beta, best_value)

            if alpha >= beta:
                self.cutoffs += 1
                break

        return best_value, best_move
