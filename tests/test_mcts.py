import unittest
import random
import math

from src.reversi import (
    State,
    initial_state,
    legal_moves,
    is_game_over,
)
from src.mcts import MCTSNode, MCTSAgent


class TestMCTS(unittest.TestCase):

    def test_initial_node(self):
        root = MCTSNode(initial_state())
        self.assertEqual(root.visits, 0)
        self.assertEqual(root.reward, 0)
        self.assertEqual(len(root.children), 0)
        self.assertEqual(len(root.untried_moves), 4)

    def test_expansion(self):
        root = MCTSNode(initial_state())
        child = root.expand(random.Random(42))

        self.assertEqual(len(root.children), 1)
        self.assertEqual(len(root.untried_moves), 3)
        self.assertIs(child.parent, root)
        self.assertEqual(child.player_just_moved, "X")
        self.assertIn(child.move, legal_moves(root.state))

    def test_unvisited_uct(self):
        root = MCTSNode(initial_state())
        child = root.expand(random.Random(42))
        self.assertEqual(child.uct(), math.inf)

    def test_uct_formula(self):
        root = MCTSNode(initial_state())
        child = root.expand(random.Random(42))

        root.visits = 100
        child.visits = 10
        child.reward = 6

        expected = 0.6 + 1.4 * math.sqrt(
            math.log(100) / 10
        )

        self.assertAlmostEqual(child.uct(), expected)

    def test_backpropagation_win(self):
        root = MCTSNode(initial_state())
        rng = random.Random(42)

        black = root.expand(rng)
        white = black.expand(rng)

        agent = MCTSAgent(iterations=1)
        agent._backpropagate(white, "X")

        self.assertEqual(root.visits, 1)
        self.assertEqual(black.visits, 1)
        self.assertEqual(white.visits, 1)

        self.assertEqual(root.reward, 0)
        self.assertEqual(black.reward, 1)
        self.assertEqual(white.reward, 0)

    def test_backpropagation_draw(self):
        root = MCTSNode(initial_state())
        rng = random.Random(42)

        black = root.expand(rng)
        white = black.expand(rng)

        agent = MCTSAgent(iterations=1)
        agent._backpropagate(white, None)

        self.assertEqual(black.reward, 0.5)
        self.assertEqual(white.reward, 0.5)
        self.assertEqual(root.reward, 0)

    def test_legal_move_and_visits(self):
        state = initial_state()
        agent = MCTSAgent(iterations=20, seed=42)

        move = agent.choose_move(state)

        self.assertIn(move, legal_moves(state))
        self.assertEqual(agent.root.visits, 20)

        total = sum(
            child.visits for child in agent.root.children
        )

        self.assertEqual(total, 20)

    def test_final_choice(self):
        agent = MCTSAgent(iterations=20, seed=42)
        move = agent.choose_move(initial_state())

        best = max(
            agent.root.children,
            key=lambda child: child.visits,
        )

        self.assertEqual(move, best.move)

    def test_reproducibility(self):
        state = initial_state()

        a = MCTSAgent(iterations=20, seed=42)
        b = MCTSAgent(iterations=20, seed=42)

        self.assertEqual(
            a.choose_move(state),
            b.choose_move(state),
        )

        self.assertEqual(
            [(c.move, c.visits, c.reward)
             for c in a.root.children],
            [(c.move, c.visits, c.reward)
             for c in b.root.children],
        )

    def test_immutable_state(self):
        state = initial_state()
        original = initial_state()

        agent = MCTSAgent(iterations=10, seed=42)
        agent.choose_move(state)

        self.assertEqual(state, original)

    def test_forced_pass(self):
        board = (
            tuple("XO-XXXXX"),
        ) + (tuple("XXXXXXXX"),) * 7

        state = State(board, "O")

        self.assertFalse(is_game_over(state))

        agent = MCTSAgent(iterations=10, seed=42)

        self.assertIsNone(agent.choose_move(state))
        self.assertEqual(agent.root.visits, 10)
        self.assertEqual(len(agent.root.children), 1)
        self.assertEqual(agent.root.children[0].reward, 0)
        self.assertEqual(
            agent.root.children[0].player_just_moved,
            "O",
        )

    def test_terminal_state(self):
        board = (tuple("XXXXXXXX"),) * 8
        state = State(board, "O")

        agent = MCTSAgent(iterations=10, seed=42)

        self.assertIsNone(agent.choose_move(state))
        self.assertEqual(len(agent.root.children), 0)
        self.assertEqual(agent.root.visits, 0)

    def test_invalid_parameters(self):
        with self.assertRaises(ValueError):
            MCTSAgent(iterations=0)

        with self.assertRaises(ValueError):
            MCTSAgent(c=-1)


if __name__ == "__main__":
    unittest.main()
