import random

# -------------------------------------------------------------------
# STRATEGY GOALS:
# - Avoid losing to paper-only bots → start around Scissors
# - Slowly shift toward Rock when it is safe (to farm rock bonus)
# - Use last 5 rounds (moving window) to detect opponent trend
# - Keep slight randomness so opponents cannot hard-counter
# - Never violate constraints (sum=100, 0<=x<=100)
# -------------------------------------------------------------------

def initial_distribution():
    # Strong vs paper bots, still flexible.
    # 0 = Rock, 1 = Paper, 2 = Scissor
    return [25, 20, 55]


# Safe validator (does NOT modify probab)
def validate(probab, inc, dec):
    new = [probab[i] + inc[i] - dec[i] for i in range(3)]
    return (
        all(0 <= x <= 100 for x in new)
        and sum(new) == 100
    )


def re_distribute(probab, data_self, data_opp):

    # ---------------- MOVING WINDOW ANALYSIS -------------------
    window = 5 if len(data_opp) >= 5 else len(data_opp)
    if window == 0:
        # first update: conservative anti-paper
        return [0, 0, 10], [10, 0, 0]    # +10 Scissor, -10 Rock

    # Sum last `window` rounds
    opp_sum = [0, 0, 0]
    for row in data_opp[-window:]:
        opp_sum[0] += row[0]
        opp_sum[1] += row[1]
        opp_sum[2] += row[2]

    # Opponent most frequent move
    opp_fav = max(range(3), key=lambda i: opp_sum[i])

    # Mapping for counters:
    # what_beats[x] = move that beats x
    what_beats = {0: 1, 1: 2, 2: 0}
    what_loses = {0: 2, 1: 0, 2: 1}

    # Base increase: add to move that beats their favorite
    inc = [0, 0, 0]
    dec = [0, 0, 0]

    # Always increase the counter-move
    inc[what_beats[opp_fav]] = 8

    # Decrease the losing move
    dec[what_loses[opp_fav]] = 8

    # ---------------- ROCK BONUS LOGIC -------------------
    # If opponent is not spamming Paper, shift slightly toward Rock
    opp_total = sum(opp_sum)
    opp_paper_rate = opp_sum[1] / opp_total if opp_total > 0 else 0

    if opp_paper_rate < 0.40:
        inc[0] += 2   # push a bit toward Rock
        dec[2] += 2   # take slightly from Scissors (we already overpower them)

    else:
        # too much opponent Paper → be safe
        inc[2] += 2   # add more Scissors (beats Paper)
        dec[0] += 2   # remove some Rock (avoid losing to Paper)

    # ---------------- RANDOMIZATION (non-exploitable) -------------------
    # ±1 jitter inside legal bounds
    r = random.choice([-1, 0, 1])
    p = random.choice([-1, 0, 1])
    s = -(r + p)   # keep sum zero so distribution stays valid

    inc = [inc[i] + (r if i == 0 else p if i == 1 else s) for i in range(3)]
    dec = [dec[i]      for i in range(3)]

    # Fix sums to exactly 10 each
    # If sum < 10, add small corrections
    inc_sum = sum(inc)
    dec_sum = sum(dec)

    # Normalize inc
    while inc_sum < 10:
        k = random.randint(0, 2)
        inc[k] += 1
        inc_sum += 1
    while inc_sum > 10:
        k = random.randint(0, 2)
        if inc[k] > 0:
            inc[k] -= 1
            inc_sum -= 1

    # Normalize dec
    while dec_sum < 10:
        k = random.randint(0, 2)
        dec[k] += 1
        dec_sum += 1
    while dec_sum > 10:
        k = random.randint(0, 2)
        if dec[k] > 0:
            dec[k] -= 1
            dec_sum -= 1

    # ---------------- FINAL SAFETY CHECK -------------------
    if not validate(probab, inc, dec):
        # safe fallback: zero net change
        return [10, 0, 0], [10, 0, 0]

    return inc, dec
