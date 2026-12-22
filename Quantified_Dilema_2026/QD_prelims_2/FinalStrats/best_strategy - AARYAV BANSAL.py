# best_strategy.py
# Tournament-ready Rock-Paper-Scissors strategy for the described simulator.
# Exposes:
#   initial_distribution()
#   re_distribute(probab, data_self, data_opp)
#
# Save this file inside the 'strategies/' folder when running the simulator.

import random

def initial_distribution():
    """Return a balanced but slightly rock-leaning starting distribution.
    Must be a list of three integers summing to 100:
    [Rock%, Paper%, Scissors%]
    """
    return [34, 33, 33]


def clamp_to_valid(dist):
    """Ensure dist is a list of three integers summing to 100 and each in [0,100]."""
    # Convert floats to ints if needed, preserve proportions otherwise
    dist = [int(round(x)) for x in dist]
    total = sum(dist)
    if total == 0:
        return [34, 33, 33]
    # Fix rounding drift
    if total != 100:
        # scale proportionally then fix residual
        scaled = [int(x * 100 / total) for x in dist]
        diff = 100 - sum(scaled)
        scaled[0] += diff
        dist = scaled
    # Clamp bounds
    dist = [max(0, min(100, x)) for x in dist]
    # Final safety: if still invalid, fallback
    if sum(dist) != 100 or len(dist) != 3:
        return [34, 33, 33]
    return dist


def re_distribute(probab, data_self, data_opp):
    """Decide increase and decrease vectors (each must be a valid distribution summing to 10).
    Returns: (inc, dec) where each is a list of three integers summing to 10.

    Strategy summary:
    - Count opponent's recent behavior (data_opp contains opponent throws as ints: 0=Rock,1=Paper,2=Scissor).
    - Apply a small SHIFT (<=10) to move probability towards the counter of opponent's dominant move.
    - Preserve a safety bias towards Rock to exploit the Rock-win bonus when safe.
    - If opponent is unpredictable, slowly bias back to Rock.
    - If any computed inc/dec would create invalid distributions, return a safe no-op:
      ([10,0,0], [10,0,0]) which results in no net change.
    """
    # Defensive copies and basic checks
    try:
        current = clamp_to_valid(probab[:])
    except Exception:
        current = [34, 33, 33]

    # Count opponent moves from data_opp (expected as lists of integers 0/1/2)
    opp_R = 0
    opp_P = 0
    opp_S = 0
    try:
        for move_block in data_opp:
            # move_block can be a list like player1 counts per internal round OR raw throws.
            # Handle both cases: if it's counts [r,p,s] or a list of throws.
            if isinstance(move_block, list) and len(move_block) == 3 and all(isinstance(x, int) for x in move_block):
                opp_R += move_block[0]
                opp_P += move_block[1]
                opp_S += move_block[2]
            else:
                # assume it's a list of integer throws 0/1/2
                for mv in move_block:
                    if mv == 0:
                        opp_R += 1
                    elif mv == 1:
                        opp_P += 1
                    elif mv == 2:
                        opp_S += 1
    except Exception:
        # If data format unexpected, fall back to neutral counts
        opp_R = opp_P = opp_S = 0

    # Determine dominant move counts (use per-block frequency if blocks exist)
    dominant = max(opp_R, opp_P, opp_S)

    # We'll return inc and dec lists that sum to 10 each.
    inc = [0, 0, 0]
    dec = [0, 0, 0]

    # Safe micro-shift; keep within ±10 total by design.
    SHIFT = 6  # moderate shift (<=10). Can be tuned to be more/less aggressive.

    # If opponent has clear dominance, counter it
    # Opponent ROCK -> play more PAPER (index 1)
    if dominant == opp_R and opp_R > opp_P + opp_S:
        inc[1] += SHIFT
        dec[0] += SHIFT
    # Opponent PAPER -> play more SCISSORS (index 2)
    elif dominant == opp_P and opp_P > opp_R + opp_S:
        inc[2] += SHIFT
        dec[1] += SHIFT
    # Opponent SCISSOR -> play more ROCK (index 0) to exploit rock bonus
    elif dominant == opp_S and opp_S > opp_R + opp_P:
        inc[0] += SHIFT
        dec[2] += SHIFT
    else:
        # Opponent is mixed / no clear dominance: use conservative adaptation
        # Slightly push toward Rock to leverage bonus but not too much
        inc = [3, 3, 4]  # sums to 10
        dec = [3, 3, 4]

    # Additional heuristic: if opponent looks like pure-paper spam (organizer bots),
    # detect high relative paper frequency in the very first block
    try:
        # If total opponent throws observed is small, check proportions
        total_obs = opp_R + opp_P + opp_S
        if total_obs > 0:
            prop_p = opp_P / total_obs
            if prop_p > 0.8:
                # Strong paper spam -> heavily favor Scissors next
                inc = [0, 0, 0]
                dec = [0, 0, 0]
                # Shift all 10 into Scissors by decreasing Rock then Paper
                dec[0] = 5
                dec[1] = 5
                inc[2] = 10
    except Exception:
        pass

    # Final safety: ensure inc and dec are valid lists of length 3, ints, and sum to 10
    def fix_to_sum10(vec):
        vec = [int(round(x)) for x in vec]
        if len(vec) != 3:
            vec = [0,0,0]
        s = sum(vec)
        if s == 0:
            # fallback evenly
            return [0,0,10]  # default put all in Scissors if nothing else
        if s != 10:
            # scale proportionally then fix residual
            scaled = [int(x * 10 / s) for x in vec]
            diff = 10 - sum(scaled)
            scaled[0] += diff
            vec = scaled
        # clamp tiny negatives/overs
        vec = [max(0, min(10, int(x))) for x in vec]
        # final adjustment
        if sum(vec) != 10:
            # adjust first element to fix
            vec[0] += (10 - sum(vec))
        return vec

    inc = fix_to_sum10(inc)
    dec = fix_to_sum10(dec)

    # Validate resulting distributions after applying inc/dec on current
    new_prob = [current[i] + inc[i] - dec[i] for i in range(3)]
    new_prob = clamp_to_valid(new_prob)

    if any(x < 0 or x > 100 for x in new_prob) or sum(new_prob) != 100:
        # safe no-op fallback required by simulator rules
        return [10, 0, 0], [10, 0, 0]

    return inc, dec
