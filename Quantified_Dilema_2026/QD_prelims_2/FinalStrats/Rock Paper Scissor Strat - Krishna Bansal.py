# your_strategy.py
import random

# ---------------------------------------------------------
# INITIAL DISTRIBUTION
# ---------------------------------------------------------
def initial_distribution():
    # Tuned: slight rock+scissor bias as requested (40/20/40)
    return [40, 20, 40]


# ---------------------------------------------------------
# HELPERS
# ---------------------------------------------------------
def validate_prob(probab, exp_sum):
    if not isinstance(probab, list) or len(probab) != 3:
        return False
    for x in probab:
        if not isinstance(x, int) or x < 0 or x > exp_sum:
            return False
    return sum(probab) == exp_sum


def _weighted_last3(data):
    """
    Weighted rounds: 1 (older), 2 (mid), 4 (most recent)
    Returns normalized frequencies [R%,P%,S%]
    """
    n = len(data)
    if n == 0:
        return None

    if n == 1:
        rounds = [data[-1]]
        weights = [4]
    elif n == 2:
        rounds = data[-2:]
        weights = [2, 4]
    else:
        rounds = data[-3:]
        weights = [1, 2, 4]

    wR = wP = wS = 0
    total = 0

    for w, rnd in zip(weights, rounds):
        R, P, S = rnd
        wR += w*R
        wP += w*P
        wS += w*S
        total += w * (R + P + S)

    if total == 0:
        return None

    return [wR/total, wP/total, wS/total]


# ---------------------------------------------------------
# MAIN STRATEGY LOGIC
# ---------------------------------------------------------
def re_distribute(probab, data_self, data_opp):

    # Always-safe fallback move
    NOOP = ([10,0,0], [10,0,0])

    try:
        if len(data_opp) == 0:
            return NOOP

        freq = _weighted_last3(data_opp)
        if freq is None:
            return NOOP

        oppR, oppP, oppS = freq

        # -------------------------------------------
        # DOMINATION (>= 60%)
        # -------------------------------------------

        # Paper dominating → go Scissor
        if oppP >= 0.60:
            amt = random.randint(7, 9)
            inc = [0, 0, amt]
            dec = [amt, 0, 0]     # remove rock
            newp = [probab[i] + inc[i] - dec[i] for i in range(3)]
            return (inc, dec) if validate_prob(newp, 100) else NOOP

        # Rock dominating → go Paper (rock gives bonus)
        if oppR >= 0.60:
            amt = random.randint(8, 9)
            inc = [0, amt, 0]
            dec = [0, 0, amt]     # remove scissor
            newp = [probab[i] + inc[i] - dec[i] for i in range(3)]
            return (inc, dec) if validate_prob(newp, 100) else NOOP

        # Scissor dominating → go Rock
        if oppS >= 0.60:
            amt = random.randint(7, 8)
            inc = [amt, 0, 0]
            dec = [0, amt, 0]     # remove paper
            newp = [probab[i] + inc[i] - dec[i] for i in range(3)]
            return (inc, dec) if validate_prob(newp, 100) else NOOP

        # -------------------------------------------
        # TRENDS (45–60%)
        # -------------------------------------------

        # Paper trending → increase Scissor
        if 0.45 <= oppP < 0.60:
            amt = random.randint(4, 5)
            inc = [0, 0, amt]
            dec = [amt, 0, 0]
            newp = [probab[i] + inc[i] - dec[i] for i in range(3)]
            return (inc, dec) if validate_prob(newp, 100) else NOOP

        # Rock trending → increase Paper
        if 0.45 <= oppR < 0.60:
            amt = random.randint(4, 5)
            inc = [0, amt, 0]
            dec = [0, 0, amt]
            newp = [probab[i] + inc[i] - dec[i] for i in range(3)]
            return (inc, dec) if validate_prob(newp, 100) else NOOP

        # Scissor trending → increase Rock
        if 0.45 <= oppS < 0.60:
            amt = random.randint(4, 5)
            inc = [amt, 0, 0]
            dec = [0, amt, 0]
            newp = [probab[i] + inc[i] - dec[i] for i in range(3)]
            return (inc, dec) if validate_prob(newp, 100) else NOOP

        # -------------------------------------------
        # BALANCED CASE
        # -------------------------------------------
        # Rock bias because rock wins give extra bonus
        inc = [4, 3, 3]  # +4 rock, +3 paper, +3 scissor

        # Decrease the most dominant current probability to stabilize
        idx = probab.index(max(probab))
        dec = [0,0,0]
        dec[idx] = 10

        newp = [probab[i] + inc[i] - dec[i] for i in range(3)]
        return (inc, dec) if validate_prob(newp, 100) else NOOP

    except Exception:
        return NOOP
