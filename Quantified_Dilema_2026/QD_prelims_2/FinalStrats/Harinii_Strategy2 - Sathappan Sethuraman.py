import random

STRATEGY_NAME = "Harinii_Strategy"

def initial_distribution():
    # Start slightly Rock-biased for bonus
    return [40, 30, 30]  # [Rock, Paper, Scissors]

def clamp_change(old, target):
    """
    Adjust each value toward target within ±10 limit per round.
    """
    new = []
    for o, t in zip(old, target):
        diff = t - o
        if diff > 10:
            new.append(o + 10)
        elif diff < -10:
            new.append(o - 10)
        else:
            new.append(o + diff)
    return new

def re_distribute(probab, data_self, data_opp):
    """
    Adaptive redistribution with meta-level randomness.
    """
    if not data_opp:
        return probab  # First round

    # Count opponent moves
    r = data_opp.count("R")
    p = data_opp.count("P")
    s = data_opp.count("S")
    total = max(1, r + p + s)

    r_ratio = r / total
    p_ratio = p / total
    s_ratio = s / total

    # --- Type 1: Pure PAPER bot ---
    if p_ratio >= 0.95:
        target = [0, 0, 100]  # spam Scissors
        return clamp_change(probab, target)

    # --- Type 2: Rock-Lover ---
    if r_ratio > 0.6:
        target = [10, 80, 10]  # mostly Paper
        return clamp_change(probab, target)

    # --- Type 3: Scissor spammers ---
    if s_ratio > 0.6:
        target = [90, 10, 0]   # mostly Rock for bonus
        return clamp_change(probab, target)

    # --- Type 4: Mixed / Smart opponents ---
    last_self = data_self[-20:] if len(data_self) >= 20 else data_self
    last_opp = data_opp[-20:]

    opp_p = last_opp.count("P")
    # Adjust Rock target depending on recent Paper-heavy behavior
    if opp_p / max(1, len(last_opp)) > 0.5:
        rock_target = 55
    else:
        rock_target = 70

    # Introduce tiny randomness ±5 to break predictability
    rock_target = min(max(rock_target + random.randint(-5, 5), 40), 80)
    paper_target = 20 + random.randint(-3, 3)  # keep small variation
    scissor_target = 100 - rock_target - paper_target
    scissor_target = max(scissor_target, 0)

    target = [rock_target, paper_target, scissor_target]
    return clamp_change(probab, target)
