# MyBot.py - Rock Paper Scissors Strategy with Adaptive Probability Distribution

import random
# chinmay.tapmimpl2023 - CHINMAY KHARE
# We will maintain internal state using module-level variables.
# The simulator passes us 'dataself' and 'dataopp', but does not
# persist our own state, so we reconstruct from dataopp each time.

def initial_distribution():
    """
    Return initial probability distribution [Rock, Paper, Scissor],
    as integers summing to 100.
    Rock-heavy start to exploit bonus point.
    """
    return [50, 25, 25]  # 50% Rock, 25% Paper, 25% Scissor


def _estimate_opp_distribution(dataopp):
    """
    dataopp: list of rounds; each element is a list [player_counts, ...]
    From the simulator code, each round result is (player1, player2, coin1, coin2)
    and 'dataopp' stores player2 (or player1) frequency arrays over internal matches.
    
    Each player_counts is a list [rock_count, paper_count, scissor_count].
    We aggregate over all past rounds and convert to percentages.
    """
    total_rock = 0
    total_paper = 0
    total_scissor = 0

    for round_result in dataopp:
        if not round_result:
            continue
        counts = round_result[0]  # player throw counts; shape [3]
        if len(counts) != 3:
            continue
        total_rock += counts[0]
        total_paper += counts[1]
        total_scissor += counts[2]

    total = total_rock + total_paper + total_scissor
    if total == 0:
        # No info: assume uniform opponent
        return [33, 33, 34]

    # Convert to integer probabilities summing to 100
    pr = int(round(100 * total_rock / total))
    pp = int(round(100 * total_paper / total))
    ps = 100 - pr - pp
    return [pr, pp, ps]


def _best_response(opp_prob):
    """
    Given opponent distribution [pR, pP, pS],
    compute a target distribution that:
      - Exploits Rock bonus,
      - Still responds to opponent bias.

    Rough intuition:
      - If opp plays Rock a lot: favor Paper (to win) but keep some Rock for bonus when it wins.
      - If opp plays Paper a lot: favor Scissor, but again keep some Rock.
      - If opp plays Scissor a lot: favor Rock (since Rock beats Scissor and gets bonus).
    """
    pR, pP, pS = opp_prob

    # Score weights for each of our throws,
    # combining win expectation and Rock bonus.
    # This is heuristic, not analytical.
    score_R = (pS) * 1.3  # Rock beats Scissor + bonus
    score_P = (pR) * 1.0  # Paper beats Rock
    score_S = (pP) * 1.0  # Scissor beats Paper

    total_score = score_R + score_P + score_S
    if total_score == 0:
        return [50, 25, 25]  # fallback to default

    # Convert to probabilities
    pr = int(round(100 * score_R / total_score))
    pp = int(round(100 * score_P / total_score))
    ps = 100 - pr - pp

    # Ensure no zero-prob to avoid being too predictable
    # (but still keep them integers summing to 100)
    for i, v in enumerate((pr, pp, ps)):
        if v == 0:
            if i == 0:
                pr = 1
            elif i == 1:
                pp = 1
            else:
                ps = 1
    s = pr + pp + ps
    if s != 100:
        # Normalize again quickly
        scale = 100.0 / s
        pr = int(round(pr * scale))
        pp = int(round(pp * scale))
        ps = 100 - pr - pp

    return [pr, pp, ps]


def _bounded_delta(current, target, max_total_change=10):
    """
    Given current distribution [cR,cP,cS] and desired target [tR,tP,tS],
    compute (increase, decrease) arrays each of len 3,
    such that:
      - new = current + increase - decrease
      - sum(increase) <= 10
      - sum(decrease) <= 10
      - changes move us towards target.

    We prioritize moving weight away from the farthest-oversized components
    and towards the farthest-undersized ones.
    """
    current = list(current)
    target = list(target)

    # Compute desired diff = target - current
    diffs = [t - c for t, c in zip(target, current)]

    increase = [0, 0, 0]
    decrease = [0, 0, 0]

    # Indices sorted by how far below target they are (ascending diff)
    need_up = sorted(
        [i for i in range(3) if diffs[i] > 0],
        key=lambda i: -diffs[i]
    )
    # Indices sorted by how far above target they are
    need_down = sorted(
        [i for i in range(3) if diffs[i] < 0],
        key=lambda i: diffs[i]
    )

    remaining_inc = max_total_change
    remaining_dec = max_total_change

    # Simple greedy move: pull from biggest surplus to biggest deficit
    for up_i in need_up:
        if remaining_inc <= 0:
            break
        want = diffs[up_i]

        # pull from any oversupplied index
        for down_i in need_down:
            if remaining_inc <= 0 or remaining_dec <= 0:
                break
            surplus = -diffs[down_i]
            if surplus <= 0:
                continue

            move = min(want, surplus, remaining_inc, remaining_dec)
            if move <= 0:
                continue

            increase[up_i] += move
            decrease[down_i] += move
            diffs[up_i] -= move
            diffs[down_i] += move
            remaining_inc -= move
            remaining_dec -= move

            if diffs[up_i] <= 0:
                break

    return increase, decrease


def redistribute(probab, dataself, dataopp):
    """
    Called after each coin round.
    probab: current [R,P,S]
    dataself, dataopp: history. We only use dataopp to infer opponent behavior.

    Must return two lists:
       increase = [dR+, dP+, dS+]
       decrease = [dR-, dP-, dS-]
    with sum(increase) <= 10 and sum(decrease) <= 10.
    """
    # Standardize probab as list in case it's a tuple
    if not isinstance(probab, list):
        probab = list(probab)

    # 1. Estimate opponent behavior from full history so far
    opp_est = _estimate_opp_distribution(dataopp)

    # 2. Design a target distribution responding to that behavior
    target = _best_response(opp_est)

    # 3. Move at most 10 weight in each direction towards target
    inc, dec = _bounded_delta(probab, target, max_total_change=10)

    return inc, dec
