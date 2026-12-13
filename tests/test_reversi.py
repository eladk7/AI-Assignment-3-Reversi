import unittest

from src.reversi import (
    initial_state,
    legal_moves,
    apply_move,
    is_game_over,
    count_sequences
)


class TestReversi(unittest.TestCase):

    def test_initial_moves(self):
        expected = [(2, 3), (3, 2), (4, 5), (5, 4)]
        self.assertEqual(legal_moves(initial_state()), expected)

    def test_apply_move(self):
        state = initial_state()
        new_state = apply_move(state, (4, 5))

        self.assertEqual(new_state.board[4][4], "X")
        self.assertEqual(new_state.board[4][5], "X")
        self.assertEqual(new_state.player, "O")
        self.assertEqual(state.board[4][4], "O")
        self.assertEqual(state.board[4][5], "-")

    def test_initial_not_terminal(self):
        self.assertFalse(is_game_over(initial_state()))

    def test_sequence_counts(self):
        expected = {
            1: 4,
            2: 12,
            3: 56,
            4: 244,
            5: 1396
        }

        for depth, target in expected.items():
            with self.subTest(depth=depth):
                actual = count_sequences(initial_state(), depth)

                print(
                    f"Depth {depth}: "
                    f"actual={actual}, expected={target}"
                )

                self.assertEqual(actual, target)


if __name__ == "__main__":
    unittest.main()

class TestEdgeCases(unittest.TestCase):

    def test_illegal_move(self):
        with self.assertRaises(ValueError):
            apply_move(initial_state(), (0, 0))

    def test_illegal_pass(self):
        with self.assertRaises(ValueError):
            apply_move(initial_state(), None)

    def test_forced_pass(self):
        from src.reversi import State

        board = (tuple("XO-XXXXX"),) + (tuple("XXXXXXXX"),) * 7
        state = State(board, "O")

        self.assertEqual(legal_moves(state), [])
        self.assertFalse(is_game_over(state))

        new_state = apply_move(state, None)

        self.assertEqual(new_state.player, "X")
        self.assertEqual(new_state.board, state.board)
        self.assertEqual(legal_moves(new_state), [(0, 2)])

    def test_terminal_with_empty_cells(self):
        from src.reversi import State

        state = State((tuple("XXXXXXX-"),) * 8, "O")

        self.assertTrue(is_game_over(state))

        with self.assertRaises(ValueError):
            apply_move(state, None)

    def test_winner(self):
        from src.reversi import State, winner

        black = State((tuple("XXXXXXXX"),) * 8, "O")
        white = State((tuple("OOOOOOOO"),) * 8, "X")

        self.assertEqual(winner(black), "X")
        self.assertEqual(winner(white), "O")

    def test_tie(self):
        from src.reversi import State, winner

        state = State((tuple("XXXXOOOO"),) * 8, "X")

        self.assertTrue(is_game_over(state))
        self.assertIsNone(winner(state))
