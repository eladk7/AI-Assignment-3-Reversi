# AI Assignment 3 - Reversi and Agent Tournament

## 1. Environment

- Language: Python 3.14.6
- CPU: Intel Core i7-6500U @ 2.50 GHz
- Physical cores: 2
- Logical processors: 4
- Operating system: Windows
- External Python dependencies: None

## 2. Project Structure

- src/reversi.py - Game rules and state representation
- src/evaluation.py - Evaluation functions
- src/agents.py - Random and Greedy agents
- src/game.py - Game manager
- src/minimax.py - Minimax search
- src/alpha_beta.py - Alpha-Beta pruning
- src/mcts.py - Monte Carlo Tree Search
- src/bitboard.py - Optimized random simulations
- src/elo.py - Elo rating calculations
- src/tournament.py - Tournament execution
- src/analyze_tournament.py - Tournament analysis
- src/heuristic_experiment.py - Evaluation comparison
- src/exploration_experiment.py - UCT coefficient comparison
- tests/ - Automated unit tests
- results/ - Saved experimental results

## 3. Running the Project

Run all commands from the project root.

### Automated tests

    python -m unittest discover -s tests -v

Expected result: 58 tests passed.

### Minimax benchmark

    python -m src.minimax_benchmark

### Alpha-Beta benchmark

    python -m src.alpha_beta_benchmark

### MCTS demonstration and optimization

    python -m src.mcts_demo
    python -m src.mcts_benchmark

### Tournament smoke test - 56 games

    python -m src.tournament --smoke

### Full tournament - 560 games

    python -m src.tournament

### Analyze saved tournament results

    python -m src.analyze_tournament

### Additional experiments

    python -m src.heuristic_experiment
    python -m src.exploration_experiment

Note: Running experiments again may overwrite existing
result files. Back up the results directory first.
The full tournament is not required to analyze saved results.

## 4. Evaluation Functions

Disk heuristic:
    h = disk_difference

Custom heuristic:
    h = disk_difference
        + 5 * mobility_difference
        + 25 * corner_difference

Terminal values:
- VICTORY = 10**20
- LOSS = -(10**20)
- TIE = 0

Alpha-Beta initial bounds:
- alpha = LOSS - 1
- beta = VICTORY + 1

All terminal constants and search bounds are integers.

## 5. Search Configuration

- Minimax benchmark depths: 2, 3, 4
- Alpha-Beta benchmark depths: 2, 3, 4
- Benchmark positions: 30
- Benchmark seed: 42
- Unordered search: row-column order
- Ordered Alpha-Beta: corners first, then row-column order
- Greedy and deterministic search ties: first best move
- MCTS expansion: uniform random unexpanded action
- MCTS selection ties: first matching child
- MCTS final decision: highest visit count
- MCTS final ties: first matching child
- MCTS rewards: win=1, draw=0.5, loss=0
- MCTS default exploration coefficient: 1.4
- MCTS iteration budgets: 50, 200, 500
- MCTS demonstration seed: 42

Bitboard optimization is used for random rollouts.
It does not change the MCTS reward or selection rules.

## 6. Tournament Configuration

Agents:
- Random
- Greedy
- Minimax2
- AlphaBeta2
- AlphaBeta4
- MCTS50
- MCTS200
- MCTS500

All Minimax and Alpha-Beta tournament agents use the
custom heuristic. Alpha-Beta uses corners-first ordering.

- Base seed: 42
- Agent pairs: 28
- Openings per pair: 10
- Random legal moves per opening: 4
- Games per opening: 2, with swapped agent colors
- Total games: 560
- Opening seed: 42 + pair_id * 1000 + opening_id
- X agent seed: 42 + game_id * 2
- O agent seed: X agent seed + 1

Decision times include choose_move calls with legal moves.
Forced passes are counted separately.

## 7. Elo Configuration

- Initial rating: 1500
- K-factor: 32
- Number of result shuffles: 10
- Shuffle seed: 2026
- Both ratings are updated from pre-game ratings.
- Ratings are reset before each shuffle.
- Final ratings are averaged across the ten shuffles.

## 8. Additional Experiments

### Heuristic comparison

- Algorithm: ordered Alpha-Beta
- Depth: 2
- Heuristics: disk and custom
- Opponents: Random, Greedy, MCTS50
- Openings per opponent: 10
- Total games: 120
- Base seed: 2027
- Opening seed:
  2027 + opponent_id * 1000 + opening_id
- Opponent seed:
  opening_seed * 2 + int(color == "O")

### Exploration coefficient comparison

- Algorithm: FastMCTS
- Iterations: 200
- Exploration coefficients: 0.5, 1.4, 2.0
- Opponents: AlphaBeta2, MCTS50
- Openings per opponent: 5
- Total games: 60
- Base seed: 2028
- Opening seed:
  2028 + opponent_id * 1000 + opening_id
- Agent seed:
  opening_seed * 4 + int(color == "O")
- Opponent seed: agent_seed + 2

Both experiments use matched openings, colors and seeds.

## 9. Main Result Files

- results/final_tests.txt
- results/minimax_benchmark.txt
- results/alpha_beta_benchmark.csv
- results/alpha_beta_benchmark.txt
- results/mcts_demo.txt
- results/mcts_optimization.txt
- results/bitboard_validation.txt
- results/tournament_smoke.csv
- results/tournament_full.csv
- results/analysis_full.txt
- results/elo_summary_full.csv
- results/elo_shuffles_full.csv
- results/pairwise_full.csv
- results/heuristic_experiment.csv
- results/heuristic_experiment.txt
- results/exploration_experiment.csv
- results/exploration_experiment.txt
- results/hardware.txt

## 10. Validation

All 58 automated tests passed.

Expected and actual sequence counts:
- Depth 1: 4
- Depth 2: 12
- Depth 3: 56
- Depth 4: 244
- Depth 5: 1396

Bitboard validation:
- 100 complete games
- 6137 positions
- 50348 legal moves
- 39 forced passes
- 100 terminal states

All bitboard comparisons passed.
