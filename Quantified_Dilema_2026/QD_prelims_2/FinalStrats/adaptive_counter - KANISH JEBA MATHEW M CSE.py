# adaptive_master.py
# Deep, efficient, winning strategy for Quantified Dilemma Prelims-2
# - Long, well-documented, robust against static, adaptive and reactive opponents
# - Uses weighted frequency estimators, momentum, simple Markov-like transitions
# - Uses simulated-exploit checks and anti-exploitation randomization
# - Always obeys the ±10 update rule and returns integer increases/decreases

import math
import random
from collections import deque, defaultdict

# -----------------------------
# Configuration / Tunables
# -----------------------------
WINDOW = 20               # how many mini-rounds to analyze (the simulator already uses 20 per coin)
MAX_UPDATE = 10           # simulator requires sum(increase)==10 and sum(decrease)==10
ROCK_BONUS = 1            # extra points when winning with Rock (for reasoning only)
RECENCY_DECAY = 0.85      # weight multiplier for recency (EWMA style)
RNG = random.Random(123456)  # deterministic randomness for reproducibility

# Global memory to keep per-opponent fingerprints (module-level persists across calls)
_opponent_memory = {}

# -----------------------------
# Utility helpers
# -----------------------------

def clamp(x, a, b):
    return max(a, min(b, x))


def safe_int_round_list(ls):
    """Round a list of floats to ints while keeping the sum constant.
    Uses a largest-remainder method.
    """
    flo = [float(x) for x in ls]
    ints = [int(math.floor(x)) for x in flo]
    deficit = int(round(sum(flo) - sum(ints)))
    remainders = sorted(range(len(flo)), key=lambda i: flo[i] - ints[i], reverse=True)
    for i in range(deficit):
        ints[remainders[i]] += 1
    return ints


def entropy_from_counts(counts):
    s = sum(counts)
    if s == 0:
        return 0.0
    ent = 0.0
    for c in counts:
        if c <= 0:
            continue
        p = c / s
        ent -= p * math.log2(p)
    return ent


def weighted_freq(recent_rounds, decay=RECENCY_DECAY):
    """Compute weighted frequencies for rock/paper/scissor over recent_rounds.
    recent_rounds: list of [r,p,s] from oldest -> newest
    Returns normalized percentages [r_pct, p_pct, s_pct]
    """
    weights = []
    w = 1.0
    for _ in range(len(recent_rounds)):
        weights.append(w)
        w *= decay
    weights = list(reversed(weights))  # newest has highest weight
    total_weights = sum(weights)
    acc = [0.0, 0.0, 0.0]
    for row,wt in zip(recent_rounds, weights):
        acc[0] += row[0] * wt
        acc[1] += row[1] * wt
        acc[2] += row[2] * wt
    s = sum(acc)
    if s == 0:
        return [0.0,0.0,0.0]
    return [acc[0]/s*100.0, acc[1]/s*100.0, acc[2]/s*100.0]


# -----------------------------
# Validation helper (local copy, do not modify simulator's own)
# -----------------------------

def _validate_local(probab, inc, dec):
    if not (isinstance(probab, list) and len(probab) == 3):
        return False
    if not (isinstance(inc, list) and isinstance(dec, list) and len(inc) == 3 and len(dec) == 3):
        return False
    if any((not isinstance(x,int)) for x in inc+dec):
        return False
    if sum(inc) != MAX_UPDATE or sum(dec) != MAX_UPDATE:
        return False
    new = [probab[i] + inc[i] - dec[i] for i in range(3)]
    if any(x < 0 or x > 100 for x in new):
        return False
    return sum(new) == 100


# -----------------------------
# Convert a target distribution into (inc, dec) respecting ±MAX_UPDATE
# Uses proportional allocation and then integer-adjusts.
# -----------------------------

def deltas_for_target(probab, target):
    """Given current probab and desired integer target distribution (sum 100),
    compute increase and decrease arrays that obey the MAX_UPDATE limit.
    """
    # Desired difference
    diff = [target[i] - probab[i] for i in range(3)]

    inc = [0,0,0]
    dec = [0,0,0]

    # Positive part -> inc, negative -> dec
    for i in range(3):
        if diff[i] > 0:
            inc[i] = diff[i]
        elif diff[i] < 0:
            dec[i] = -diff[i]

    inc_sum = sum(inc)
    dec_sum = sum(dec)

    # If both zero, return neutral no-op
    if inc_sum == 0 and dec_sum == 0:
        # return neutral 10/10 that results net zero
        return [MAX_UPDATE,0,0], [MAX_UPDATE,0,0]

    # Scale inc and dec so total change <= MAX_UPDATE each
    # We scale down proportionally if sum > MAX_UPDATE
    if inc_sum > 0:
        scale_inc = min(1.0, MAX_UPDATE / inc_sum)
    else:
        scale_inc = 0.0
    if dec_sum > 0:
        scale_dec = min(1.0, MAX_UPDATE / dec_sum)
    else:
        scale_dec = 0.0

    inc_scaled = [inc[i] * scale_inc for i in range(3)]
    dec_scaled = [dec[i] * scale_dec for i in range(3)]

    # Convert to integers while preserving sums == MAX_UPDATE
    inc_int = safe_int_round_list(inc_scaled)
    dec_int = safe_int_round_list(dec_scaled)

    # If rounding gave incorrect totals, adjust greedily
    while sum(inc_int) > MAX_UPDATE:
        # remove 1 from largest element
        idx = max(range(3), key=lambda i: inc_int[i])
        inc_int[idx] -= 1
    while sum(inc_int) < MAX_UPDATE:
        idx = max(range(3), key=lambda i: (inc_scaled[i] - inc_int[i]))
        inc_int[idx] += 1

    while sum(dec_int) > MAX_UPDATE:
        idx = max(range(3), key=lambda i: dec_int[i])
        dec_int[idx] -= 1
    while sum(dec_int) < MAX_UPDATE:
        idx = max(range(3), key=lambda i: (dec_scaled[i] - dec_int[i]))
        dec_int[idx] += 1

    # Final safety clamp
    for i in range(3):
        inc_int[i] = clamp(int(inc_int[i]), 0, MAX_UPDATE)
        dec_int[i] = clamp(int(dec_int[i]), 0, MAX_UPDATE)

    if not _validate_local(probab, inc_int, dec_int):
        # fallback neutral safe update
        return [MAX_UPDATE,0,0], [MAX_UPDATE,0,0]

    return inc_int, dec_int


# -----------------------------
# Opponent modeling & prediction
# -----------------------------

def fingerprint_from_history(data_opp):
    """Create a lightweight fingerprint for opponent based on early rounds.
    This helps us distinguish opponents while keeping memory small.
    """
    if not data_opp:
        return None
    key = tuple(tuple(row) for row in (data_opp[:3] if len(data_opp) >= 3 else data_opp))
    return key


def classify_opponent(weighted_pct, recent_counts):
    """Return a classification and confidence.
    Classes: 'paper-heavy', 'rock-heavy', 'scissor-heavy', 'balanced', 'random'
    """
    r_pct, p_pct, s_pct = weighted_pct
    ent = entropy_from_counts(recent_counts)

    # thresholds tuned by heuristics
    if p_pct > 65:
        return 'paper-heavy', p_pct
    if r_pct > 65:
        return 'rock-heavy', r_pct
    if s_pct > 65:
        return 'scissor-heavy', s_pct
    # low entropy => predictable
    if ent < 0.8:
        return 'predictable', 100 - ent * 10
    # high entropy => near-random
    if ent > 1.5:
        return 'random', ent
    return 'balanced', max(r_pct,p_pct,s_pct)


# Simple simulation of opponent reaction to our candidate move
# We assume conservative opponent: small shift toward counter of our previous move

def simulate_opponent_response(prior_probab, opp_weighted_pct, my_candidate_probab):
    """Return a hypothesized next-weighted-opponent-percentages.
    This is a lightweight heuristic to avoid being exploited by reactive opponents.
    """
    # Hypothesis: opponent shifts up to 5% toward move that beats our previous prominent move
    # Determine our prominent move
    prominent = max(range(3), key=lambda i: prior_probab[i])
    # What beats prominent? beats = {0:1,1:2,2:0}
    beats = (1,2,0)
    shift = 5.0
    new_pct = list(opp_weighted_pct[:])
    b = beats[prominent]
    # move mass taken proportionally from others
    take = min(shift, 15.0)
    new_pct[b] = clamp(new_pct[b] + take, 0.0, 100.0)
    # normalize down others proportionally
    others = [i for i in range(3) if i != b]
    total_others = new_pct[others[0]] + new_pct[others[1]]
    if total_others > 0:
        factor = (100.0 - new_pct[b]) / total_others
        new_pct[others[0]] *= factor
        new_pct[others[1]] *= factor
    else:
        # fallback equal split
        new_pct[others[0]] = new_pct[others[1]] = (100.0 - new_pct[b]) / 2.0
    return new_pct


# Expected score calculator (approximate)
# We compute expected win rate per single throw and give extra weight for Rock wins (bonus)
def expected_score_for_distribution(my_dist, opp_pct):
    # my_dist: [r,p,s] ints summing 100
    # opp_pct: percentages [r_pct,p_pct,s_pct]
    # Return expected net points per match (higher is better)
    # Using RPS payoff: win=1 (+bonus if our throw is rock), loss= -1?, but simulator counts ties as 0 and losses 0; coins are per mini-round wins.
    # For estimation, we'll use win_probability - opponent_win_probability + rock_bonus*rock_win_prob
    r,p,s = [x/100.0 for x in my_dist]
    or_, op, os = [x/100.0 for x in opp_pct]
    # win probabilities
    win_r = r * op  # Rock beats Paper
    win_p = p * os  # Paper beats Scissor
    win_s = s * or_ # Scissor beats Rock
    total_win = win_r + win_p + win_s
    # opponent win probabilities (symmetric)
    lose_r = r * os
    lose_p = p * or_
    lose_s = s * op
    total_lose = lose_r + lose_p + lose_s
    # rock bonus adds when we win with rock
    rock_win = win_r
    score = total_win - total_lose + ROCK_BONUS * rock_win
    return score


# -----------------------------
# Public API required by simulator
# -----------------------------

def initial_distribution():
    # Start with a carefully chosen balanced-but-rock-incentivized distribution.
    # Rock gives bonus points, so we begin with a modest rock bias.
    # Use deterministic seed to keep reproducible behaviour.
    return [38, 31, 31]


def re_distribute(probab, data_self, data_opp):
    # Defensive safety: if no data, return neutral no-op
    if not data_opp or len(data_opp) == 0:
        return [MAX_UPDATE, 0, 0], [MAX_UPDATE, 0, 0]

    # Fingerprint opponent so we can maintain small memory across pairing
    key = fingerprint_from_history(data_opp)
    if key is None:
        key = ('empty', len(data_opp))

    # Build recent window
    recent = data_opp[-WINDOW:] if len(data_opp) >= WINDOW else data_opp[:]
    # Convert recent aggregated counts to weighted percentages
    weighted_pct = weighted_freq(recent)
    # Also compute raw sum for entropy & predictability
    raw_recent_sum = [sum(x[i] for x in recent) for i in range(3)]

    # Classification
    classification, confidence = classify_opponent(weighted_pct, raw_recent_sum)

    # Track history in memory (counts of classifications) for this opponent fingerprint
    mem = _opponent_memory.get(key, {'seen':0, 'classes':defaultdict(int), 'last_probab': None})
    mem['seen'] += 1
    mem['classes'][classification] += 1
    mem['last_probab'] = probab[:]
    _opponent_memory[key] = mem

    # Heuristics: strong counter-targets
    targets = {
        'paper-heavy': [10, 10, 80],     # crush paper with scissors
        'rock-heavy':  [20, 70, 10],     # beat rock with paper
        'scissor-heavy':[80, 10, 10],    # beat scissors with rock
        'balanced':    [45, 30, 25],     # slight rock bias
        'random':      [38, 31, 31],     # play stable
        'predictable': [40, 30, 30],     # exploit predictability with rock bias
    }

    # Base target depending on classification
    if classification in targets:
        base_target = targets[classification]
    else:
        base_target = [38,31,31]

    # If opponent is highly confident paper-heavy, be more extreme
    if classification == 'paper-heavy' and confidence > 80:
        base_target = [5, 5, 90]

    # If opponent shows significant momentum away/toward a move, adapt further
    # momentum: compare last half vs previous half
    half = max(1, len(recent)//2)
    first_half = recent[:half]
    second_half = recent[-half:]
    first_sum = [sum(x[i] for x in first_half) for i in range(3)]
    second_sum = [sum(x[i] for x in second_half) for i in range(3)]
    momentum = [second_sum[i] - first_sum[i] for i in range(3)]

    # If opponent is trending toward playing a move, prepare to counter the trend
    trend_move = max(range(3), key=lambda i: momentum[i])
    if momentum[trend_move] > max(5, 0.05 * sum(second_sum)):
        # trend significant -> bias target against trend
        # if trend_move==1 (paper), favor scissors, etc.
        counter_map = {0:[20,70,10], 1:[10,10,80], 2:[80,10,10]}
        trend_target = counter_map[trend_move]
        # blend base_target and trend_target with weighting
        blend = 0.6
        base_target = [int(blend*trend_target[i] + (1-blend)*base_target[i]) for i in range(3)]

    # Anti-adaptation: if opponent appears to react to our last distribution
    # detect by correlation between our last changes and change in their weighted pct
    last_probab = mem.get('last_probab')
    reactive_flag = False
    if last_probab is not None and len(recent) >= 2:
        # approximate their previous weighted pct (excluding newest)
        prev_recent = data_opp[-(WINDOW+1):-1] if len(data_opp) > WINDOW else data_opp[:-1]
        if prev_recent:
            prev_pct = weighted_freq(prev_recent)
            # compute delta of opponent and delta of our last probab
            opp_delta = [weighted_pct[i] - prev_pct[i] for i in range(3)]
            my_delta = [probab[i] - last_probab[i] for i in range(3)]
            # check if their change tends to move toward beating our change
            # e.g., if we increased rock, they increased paper
            beats = (1,2,0)
            score = 0
            for i in range(3):
                if my_delta[i] > 0 and opp_delta[beats[i]] > 0:
                    score += 1
            if score >= 1:
                reactive_flag = True

    # If opponent is reactive, we must avoid being exploited.
    # We'll compute a small candidate set of targets and simulate expected scores,
    # then pick the best one after simulating a mild opponent reaction.
    candidate_targets = []

    # always include base and some neighbors
    candidate_targets.append(base_target)
    # small perturbations around base: more rock, more paper, more scissor
    candidate_targets.append([min(100, base_target[0]+10), max(0, base_target[1]-5), max(0, base_target[2]-5)])
    candidate_targets.append([max(0, base_target[0]-5), min(100, base_target[1]+10), max(0, base_target[2]-5)])
    candidate_targets.append([max(0, base_target[0]-5), max(0, base_target[1]-5), min(100, base_target[2]+10)])

    # ensure candidates sum to 100 and are integers
    def normalize_candidate(c):
        s = sum(c)
        if s == 100:
            return c
        # scale and round
        scaled = [x * (100.0/s) for x in c]
        return safe_int_round_list(scaled)

    candidate_targets = [normalize_candidate(c) for c in candidate_targets]

    # Evaluate candidates using expected score and simulated opponent response
    best = None
    best_score = -1e9
    for cand in candidate_targets:
        # hypothesize opponent response
        opp_after = simulate_opponent_response(probab, weighted_pct, cand)
        # compute expected score for this candidate
        score = expected_score_for_distribution(cand, opp_after)
        # add small penalty for being too deterministic if reactive_flag
        if reactive_flag:
            # prefer candidates with higher entropy to avoid exploitation
            ent = entropy_from_counts(cand)
            score -= (1.0 - ent/3.0) * 0.05
        # small randomness to break ties (deterministic RNG)
        score += RNG.random() * 1e-6
        if score > best_score:
            best_score = score
            best = cand

    # Final safety: if best is None fallback
    if best is None:
        best = base_target

    # Convert best target into inc/dec deltas respecting MAX_UPDATE
    inc, dec = deltas_for_target(probab, best)

    # Add a tiny randomized jitter occasionally to avoid full determinism (but keep valid)
    # We'll swap 1 point between two bins with low probability if it preserves validity
    if RNG.random() < 0.08:
        # try swap
        i,j = RNG.sample([0,1,2], 2)
        # apply to inc/dec in a safe way: try to move one from inc[i] to inc[j]
        if inc[i] > 0:
            inc[i] -= 1
            inc[j] += 1
            if not _validate_local(probab, inc, dec):
                # revert
                inc[i] += 1
                inc[j] -= 1

    return inc, dec
