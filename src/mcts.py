from __future__ import annotations

import math
import random
from dataclasses import dataclass, field

from src.reversi import (
    State,
    Move,
    legal_moves,
    apply_move,
    is_game_over,
    winner,
)


@dataclass
class MCTSNode:
    state: State
    parent: MCTSNode | None = None
    move: Move = None
    player_just_moved: str | None = None

    visits: int = 0
    reward: float = 0.0

    children: list[MCTSNode] = field(default_factory=list)
    untried_moves: list[Move] = field(init=False)

    def __post_init__(self):
        if is_game_over(self.state):
            self.untried_moves = []
        else:
            self.untried_moves = legal_moves(self.state) or [None]

    def uct(self, c: float = 1.4) -> float:
        if self.parent is None:
            raise ValueError("Root has no UCT score")

        if self.visits == 0:
            return math.inf

        exploitation = self.reward / self.visits

        exploration = c * math.sqrt(
            math.log(self.parent.visits) / self.visits
        )

        return exploitation + exploration

    def expand(self, rng: random.Random) -> MCTSNode:
        move = rng.choice(self.untried_moves)
        self.untried_moves.remove(move)

        child = MCTSNode(
            state=apply_move(self.state, move),
            parent=self,
            move=move,
            player_just_moved=self.state.player,
        )

        self.children.append(child)
        return child


class MCTSAgent:

    def __init__(
        self,
        iterations: int = 200,
        c: float = 1.4,
        seed: int | None = None,
    ):
        if iterations < 1:
            raise ValueError("Iterations must be positive")

        if c <= 0:
            raise ValueError("Exploration constant must be positive")

        self.iterations = iterations
        self.c = c
        self.rng = random.Random(seed)
        self.root = None

    def choose_move(self, state: State) -> Move:
        self.root = MCTSNode(state)

        if is_game_over(state):
            return None

        for _ in range(self.iterations):

            # 1. Selection
            node = self._select(self.root)

            # 2. Expansion
            if node.untried_moves:
                node = node.expand(self.rng)

            # 3. Simulation
            result = self._simulate(node.state)

            # 4. Backpropagation
            self._backpropagate(node, result)

        # Final decision: highest visit count
        best_child = max(
            self.root.children,
            key=lambda child: child.visits,
        )

        return best_child.move

    def _select(self, node: MCTSNode) -> MCTSNode:
        while not node.untried_moves and node.children:
            node = max(
                node.children,
                key=lambda child: child.uct(self.c),
            )

        return node

    def _simulate(self, state: State):
        while not is_game_over(state):
            moves = legal_moves(state)

            if moves:
                move = self.rng.choice(moves)
            else:
                move = None

            state = apply_move(state, move)

        return winner(state)

    def _backpropagate(self, node: MCTSNode, result):
        while node is not None:
            node.visits += 1

            if node.parent is not None:
                if result == node.player_just_moved:
                    node.reward += 1.0
                elif result not in ("X", "O"):
                    node.reward += 0.5

            node = node.parent


class FastMCTSAgent(MCTSAgent):

    def _simulate(self, state: State):
        from src.bitboard import fast_rollout

        return fast_rollout(state, self.rng)
