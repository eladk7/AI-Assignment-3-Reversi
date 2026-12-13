INITIAL_RATING = 1500.0
K_FACTOR = 32.0


def expected_score(rating_a, rating_b):
    return 1.0 / (
        1.0 + 10.0 ** ((rating_b - rating_a) / 400.0)
    )


def update_ratings(rating_a, rating_b, score_a, k=K_FACTOR):
    if score_a not in (0, 0.5, 1):
        raise ValueError("Invalid game score")

    expected_a = expected_score(rating_a, rating_b)
    expected_b = 1.0 - expected_a

    score_b = 1.0 - score_a

    new_a = rating_a + k * (score_a - expected_a)
    new_b = rating_b + k * (score_b - expected_b)

    return new_a, new_b


if __name__ == "__main__":
    print("ELO DEMO")
    print("Equal players:", expected_score(1500, 1500))
    print("A wins:", update_ratings(1500, 1500, 1))
    print("Draw:", update_ratings(1500, 1500, 0.5))
    print("B wins:", update_ratings(1500, 1500, 0))
    print("Underdog wins:", update_ratings(1300, 1700, 1))
