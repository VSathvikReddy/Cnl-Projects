import random
import numpy as np
# akshaya.puru - Akshaya P I
# Index mapping:
# 0 = Rock
# 1 = Paper
# 2 = Scissors

def initial_distribution():
    """
    Start balanced — no bias.
    """
    return [1/3, 1/3, 1/3]


def re_distribute(previous_probs, data_self, data_opp):
    """
    Called every round. Use opponent history to predict next move
    and counter it.
    
    data_opp: list of {"prev": x, "next": y} for opponent.
    This emits pairs of consecutive moves.
    """

    # If not enough data → stay random
    if len(data_opp) < 3:
        return [1/3, 1/3, 1/3]

    # Count frequencies of opponent's next moves
    counts = [0, 0, 0]   # [Rock, Paper, Scissors]

    for pair in data_opp:
        nxt = pair["next"]
        counts[nxt] += 1

    total = sum(counts)

    # Normalized probability of opponent's next move
    opp_next_prob = [c / total for c in counts]

    # Predict opponent’s MOST LIKELY next move
    predicted_move = np.argmax(opp_next_prob)

    # Counter mapping:
    # Rock → Paper
    # Paper → Scissors
    # Scissors → Rock

    counter = (predicted_move + 1) % 3

    # Create distribution:
    # 80% on counter-move, 20% spread to avoid predictability
    dist = [0.1, 0.1, 0.1]
    dist[counter] = 0.8

    # Normalize (safety)
    s = sum(dist)
    dist = [d/s for d in dist]

    return dist
