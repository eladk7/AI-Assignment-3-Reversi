import unittest

from src.reversi import (
    State,
    initial_state,
    legal_moves,
    apply_move
)

from src.minimax import MinimaxAgent
from src.evaluation import value, VICTORY, LOSS


class TestMinimax(unittest.TestCase):

    def test_legal_move(self):
        state = initial_state()
        agent = MinimaxAgent(depth=2)
        self.assertIn(
            agent.choose_move(state),
            legal_moves(state)
        )

    def test_node_counts(self):
        expected = {1: 5, 2: 17, 3: 73, 4: 317}

        for depth, count in expected.items():
            agent = MinimaxAgent(depth=depth)
            agent.choose_move(initial_state())
            self.assertEqual(agent.nodes, count)

    def test_depth_one_value(self):
        state = initial_state()
        agent = MinimaxAgent(depth=1)

        expected = max(
            value(apply_move(state, move), state.player)
            for move in legal_moves(state)
        )

        agent.choose_move(state)
        self.assertEqual(agent.root_value, expected)

    def test_immutability(self):
        state = initial_state()
        original = initial_state()

        MinimaxAgent(depth=3).choose_move(state)

        self.assertEqual(state, original)

    def test_terminal_win(self):
        state = State((tuple("XXXXXXXX"),) * 8, "X")
        agent = MinimaxAgent(depth=2)

        self.assertIsNone(agent.choose_move(state))
        self.assertEqual(agent.root_value, VICTORY)
        self.assertEqual(agent.nodes, 1)

    def test_terminal_loss(self):
        state = State((tuple("XXXXXXXX"),) * 8, "O")
        agent = MinimaxAgent(depth=2)

        self.assertIsNone(agent.choose_move(state))
        self.assertEqual(agent.root_value, LOSS)

    def test_forced_pass(self):
        board = (
            (tuple("XO-XXXXX"),)
            + (tuple("XXXXXXXX"),) * 7
        )

        state = State(board, "O")
        agent = MinimaxAgent(depth=2)

        self.assertIsNone(agent.choose_move(state))
        self.assertEqual(agent.root_value, LOSS)
        self.assertEqual(agent.nodes, 3)

    def test_reset_node_counter(self):
        agent = MinimaxAgent(depth=2)

        agent.choose_move(initial_state())
        agent.choose_move(initial_state())

        self.assertEqual(agent.nodes, 17)

    def test_invalid_depth(self):
        with self.assertRaises(ValueError):
            MinimaxAgent(depth=0)


if __name__ == "__main__":
    unittest.main()
