from src.agents import RandomAgent, GreedyAgent
from src.game import play_game

results = {"Random": 0, "Greedy": 0, "Tie": 0}

for i in range(100):
    random_agent = RandomAgent(seed=42 + i)
    greedy_agent = GreedyAgent()

    if i % 2 == 0:
        result = play_game(random_agent, greedy_agent)
        random_color = "X"
    else:
        result = play_game(greedy_agent, random_agent)
        random_color = "O"

    if result is None:
        results["Tie"] += 1
    elif result == random_color:
        results["Random"] += 1
    else:
        results["Greedy"] += 1

print("Games: 100")

for agent, count in results.items():
    print(f"{agent}: {count}")
