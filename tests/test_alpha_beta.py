import unittest

from src.reversi import (
    State,
    initial_state,
    legal_moves,
    apply_move
)

from src.minimax import MinimaxAgent
from src.alpha_beta import AlphaBetaAgent
from src.minimax_benchmark import generate_positions
from src.evaluation import VICTORY, LOSS


class TestAlphaBeta(unittest.TestCase):

    def test_root_values(self):
        for depth in [2, 3, 4]:
            state = initial_state()
            mm = MinimaxAgent(depth=depth)
            mm.choose_move(state)

            for ordered in [False, True]:
                ab = AlphaBetaAgent(
                    depth=depth, ordered=ordered
                )
                ab.choose_move(state)

                self.assertEqual(
                    mm.root_value, ab.root_value
                )

    def test_node_reduction(self):
        state = initial_state()
        mm = MinimaxAgent(depth=4)
        ab = AlphaBetaAgent(depth=4)

        mm.choose_move(state)
        ab.choose_move(state)

        self.assertLess(ab.nodes, mm.nodes)

    def test_random_positions(self):
        for state in generate_positions(count=5, seed=42):
            mm = MinimaxAgent(depth=2)
            mm.choose_move(state)

            for ordered in [False, True]:
                ab = AlphaBetaAgent(
                    depth=2, ordered=ordered
                )
                move = ab.choose_move(state)

                self.assertIn(move, legal_moves(state))
                self.assertEqual(
                    ab.root_value, mm.root_value
                )

                child = apply_move(state, move)
                score, _ = mm._search(
                    child, 1, state.player
                )

                self.assertEqual(score, ab.root_value)

    def test_terminal_win(self):
        state = State((tuple("XXXXXXXX"),) * 8, "X")
        ab = AlphaBetaAgent(depth=3)

        self.assertIsNone(ab.choose_move(state))
        self.assertEqual(ab.root_value, VICTORY)
        self.assertEqual(ab.nodes, 1)

    def test_terminal_loss(self):
        state = State((tuple("XXXXXXXX"),) * 8, "O")
        ab = AlphaBetaAgent(depth=3)

        self.assertIsNone(ab.choose_move(state))
        self.assertEqual(ab.root_value, LOSS)

    def test_forced_pass(self):
        board = (
            (tuple("XO-XXXXX"),)
            + (tuple("XXXXXXXX"),) * 7
        )

        state = State(board, "O")

        for ordered in [False, True]:
            ab = AlphaBetaAgent(
                depth=2, ordered=ordered
            )

            self.assertIsNone(ab.choose_move(state))
            self.assertEqual(ab.root_value, LOSS)
            self.assertEqual(ab.nodes, 3)

    def test_immutability(self):
        state = initial_state()
        AlphaBetaAgent(depth=3).choose_move(state)
        self.assertEqual(state, initial_state())

    def test_reset_counters(self):
        ab = AlphaBetaAgent(depth=3)

        ab.choose_move(initial_state())
        expected = (ab.nodes, ab.cutoffs)

        ab.choose_move(initial_state())
        self.assertEqual(
            (ab.nodes, ab.cutoffs), expected
        )

    def test_invalid_depth(self):
        with self.assertRaises(ValueError):
            AlphaBetaAgent(depth=0)


if __name__ == "__main__":
    unittest.main()
