import unittest

from src.reversi import (
    State,
    initial_state,
    legal_moves,
    get_flips
)
from src.agents import RandomAgent, GreedyAgent
from src.game import play_game


class TestAgents(unittest.TestCase):

    def test_random_legal_move(self):
        state = initial_state()
        agent = RandomAgent(seed=42)

        for _ in range(100):
            self.assertIn(
                agent.choose_move(state),
                legal_moves(state)
            )

    def test_random_reproducibility(self):
        state = initial_state()

        a = RandomAgent(seed=42)
        b = RandomAgent(seed=42)

        for _ in range(20):
            self.assertEqual(
                a.choose_move(state),
                b.choose_move(state)
            )

    def test_greedy_maximum(self):
        state = initial_state()
        agent = GreedyAgent()

        move = agent.choose_move(state)

        maximum = max(
            len(get_flips(state, m))
            for m in legal_moves(state)
        )

        self.assertEqual(
            len(get_flips(state, move)),
            maximum
        )

    def test_greedy_tie_breaking(self):
        state = initial_state()

        self.assertEqual(
            GreedyAgent().choose_move(state),
            (2, 3)
        )

    def test_agents_pass(self):
        board = (tuple("XO-XXXXX"),) + (tuple("XXXXXXXX"),) * 7
        state = State(board, "O")

        self.assertIsNone(RandomAgent(42).choose_move(state))
        self.assertIsNone(GreedyAgent().choose_move(state))

    def test_complete_game(self):
        result = play_game(
            RandomAgent(seed=42),
            GreedyAgent()
        )

        self.assertIn(result, ("X", "O", None))

    def test_illegal_agent(self):
        class IllegalAgent:
            def choose_move(self, state):
                return (0, 0)

        with self.assertRaises(ValueError):
            play_game(IllegalAgent(), GreedyAgent())

    def test_forced_pass_manager(self):
        class NeverCalledAgent:
            def choose_move(self, state):
                raise AssertionError("Agent must not be called")

        board = (tuple("XO-XXXXX"),) + (tuple("XXXXXXXX"),) * 7
        state = State(board, "O")

        result = play_game(
            GreedyAgent(),
            NeverCalledAgent(),
            start_state=state
        )

        self.assertEqual(result, "X")


if __name__ == "__main__":
    unittest.main()
