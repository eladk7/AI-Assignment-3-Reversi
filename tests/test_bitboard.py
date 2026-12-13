import unittest
import random

from src.reversi import (
    initial_state,
    legal_moves,
    apply_move,
    is_game_over,
)

from src.bitboard import (
    from_state,
    to_state,
    legal_mask,
    mask_to_moves,
    apply_bit_move,
)


class TestBitboard(unittest.TestCase):

    def test_random_games(self):
        rng = random.Random(42)

        positions = 0
        checked_moves = 0
        passes = 0
        terminal_states = 0

        for game in range(100):
            state = initial_state()

            while True:
                black, white = from_state(state)

                self.assertEqual(
                    to_state(black, white, state.player),
                    state,
                )

                if state.player == "X":
                    p, o = black, white
                else:
                    p, o = white, black

                original = legal_moves(state)
                fast = mask_to_moves(legal_mask(p, o))

                self.assertEqual(original, fast)

                fast_terminal = (
                    legal_mask(p, o) == 0
                    and legal_mask(o, p) == 0
                )

                self.assertEqual(
                    is_game_over(state),
                    fast_terminal,
                )

                positions += 1

                if fast_terminal:
                    terminal_states += 1
                    break

                next_player = (
                    "O" if state.player == "X" else "X"
                )

                for move in original:
                    r, c = move
                    bit = 1 << (r * 8 + c)

                    new_p, new_o = apply_bit_move(
                        p, o, bit
                    )

                    if state.player == "X":
                        fast_state = to_state(
                            new_p, new_o, next_player
                        )
                    else:
                        fast_state = to_state(
                            new_o, new_p, next_player
                        )

                    self.assertEqual(
                        fast_state,
                        apply_move(state, move),
                    )

                    checked_moves += 1

                if original:
                    state = apply_move(
                        state, rng.choice(original)
                    )
                else:
                    passes += 1

                    self.assertEqual(
                        apply_move(state, None),
                        to_state(
                            black, white, next_player
                        ),
                    )

                    state = apply_move(state, None)

        print("\nBITBOARD VALIDATION")
        print("Games: 100")
        print(f"Positions checked: {positions}")
        print(f"Moves checked: {checked_moves}")
        print(f"Forced passes: {passes}")
        print(f"Terminal states: {terminal_states}")
        print("All comparisons passed.")


if __name__ == "__main__":
    unittest.main()
