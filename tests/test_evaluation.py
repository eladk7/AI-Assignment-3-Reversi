import unittest

from src.reversi import State, initial_state, apply_move
from src.evaluation import *


class TestEvaluation(unittest.TestCase):

    def test_initial_state(self):
        state = initial_state()

        self.assertEqual(value(state, "X", "disk"), 0)
        self.assertEqual(value(state, "X", "custom"), 0)

    def test_disk_difference(self):
        state = apply_move(initial_state(), (4, 5))

        self.assertEqual(disk_difference(state, "X"), 3)
        self.assertEqual(disk_difference(state, "O"), -3)

    def test_mobility(self):
        state = initial_state()

        self.assertEqual(mobility_difference(state, "X"), 0)

    def test_corners(self):
        board = [list(row) for row in initial_state().board]
        board[0][0] = "X"
        board[0][7] = "X"
        board[7][7] = "O"

        state = State(tuple(tuple(row) for row in board), "X")

        self.assertEqual(corner_difference(state, "X"), 1)
        self.assertEqual(corner_difference(state, "O"), -1)

    def test_symmetry(self):
        state = apply_move(initial_state(), (4, 5))

        for heuristic in ("disk", "custom"):
            self.assertEqual(
                value(state, "X", heuristic),
                -value(state, "O", heuristic)
            )

    def test_victory_and_loss(self):
        state = State((tuple("XXXXXXXX"),) * 8, "O")

        self.assertEqual(value(state, "X"), VICTORY)
        self.assertEqual(value(state, "O"), LOSS)

    def test_tie(self):
        state = State((tuple("XXXXOOOO"),) * 8, "X")

        self.assertEqual(value(state, "X"), TIE)
        self.assertEqual(value(state, "O"), TIE)

    def test_heuristic_bounds(self):
        state = apply_move(initial_state(), (4, 5))

        for player in ("X", "O"):
            for heuristic in ("disk", "custom"):
                score = value(state, player, heuristic)

                self.assertTrue(LOSS < score < VICTORY)
                self.assertIsInstance(score, int)


if __name__ == "__main__":
    unittest.main()
