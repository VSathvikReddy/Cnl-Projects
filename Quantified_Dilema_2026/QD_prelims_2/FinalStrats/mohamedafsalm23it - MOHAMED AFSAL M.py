# Strategies/AfsalBot_counter.py
# Counter for Template-like reactive opponents + robust EV fallback

import random

def initial_distribution():
    # Start slightly scissor-biased to handle paper-heavy bots
    return [12, 28, 60]


# helpers
def _safe_int_list(x):
    try:
        return [int(x[0]), int(x[1]), int(x[2])]
    except Exception:
        return [33, 33, 34]

def _agg_recent(data, last_n):
    if not data:
        return [0,0,0]
    used = data[-last_n:]
    agg = [0,0,0]
    for row in used:
        try:
            agg[0] += int(row[0]); agg[1] += int(row[1]); agg[2] += int(row[2])
        except Exception:
            pass
    return agg

def _to_freq(counts):
    s = sum(counts)
    if s == 0:
        return [0.0, 0.0, 0.0]
    return [c / s for c in counts]

def beats(i):
    # 0 Rock -> 1 Paper; 1 Paper -> 2 Scissor; 2 Scissor -> 0 Rock
    return (i + 1) % 3

def beaten_by(i):
    return (i + 2) % 3

def _int_partition_from_floats(floats, total):
    if total == 0:
        return [0] * len(floats)
    floors = [int(f) for f in map(float, floats)]
    sum_floor = sum(floors)
    remainder = total - sum_floor
    if remainder <= 0:
        # scale down safely
        floors = [max(0, f) for f in floors]
        cur = sum(floors)
        i = 0
        while cur > total and i < len(floors):
            reduce_by = min(floors[i], cur - total)
            floors[i] -= reduce_by
            cur -= reduce_by
            i += 1
        return floors
    fracs = [floats[i] - floors[i] for i in range(len(floats))]
    idxs = sorted(range(len(fracs)), key=lambda i: (-fracs[i], -floors[i]))
    i = 0
    while remainder > 0:
        floors[idxs[i % len(idxs)]] += 1
        remainder -= 1
        i += 1
    return floors

def _safe_make_inc_dec(probab, target_weights):
    probab = _safe_int_list(probab)
    total_weight = sum(target_weights)
    if total_weight <= 0:
        inc = [10,0,0]
    else:
        floats = [(w / total_weight) * 10 for w in target_weights]
        inc = _int_partition_from_floats(floats, 10)

    # choose dec based on inverse of target_weights and current probab
    eps = 1e-6
    priority = []
    for i in range(3):
        priority.append((1.0 / (target_weights[i] + eps)) * (probab[i] + 1))
    floats = [priority[i] for i in range(3)]
    dec = _int_partition_from_floats(floats, 10)

    new_probab = [probab[i] + inc[i] - dec[i] for i in range(3)]
    if any((x < 0 or x > 100) for x in new_probab) or sum(new_probab) != 100:
        return [10,0,0], [10,0,0]
    return inc, dec

# Detection: are they Template-like?
def _is_template_like(data_self, data_opp, lookback=6, threshold=0.6):
    """
    Heuristic: For the last `lookback` rounds, check how often opponent's most frequent move
    equals beats(our_last_fav). Template-like bots will often choose the move that beats our last favorite.
    If fraction > threshold -> consider Template-like.
    """
    total = 0
    match = 0
    n = min(len(data_opp), len(data_self), lookback)
    if n == 0:
        return False
    for i in range(1, n+1):
        our_row = data_self[-i]
        opp_row = data_opp[-i]
        try:
            our_fav = max(range(3), key=lambda j: int(our_row[j]))
            opp_fav = max(range(3), key=lambda j: int(opp_row[j]))
            # Template would pick beats(our_fav)
            if opp_fav == beats(our_fav):
                match += 1
            total += 1
        except Exception:
            continue
    if total == 0:
        return False
    return (match / total) >= threshold

# Main re_distribute
def re_distribute(probab, data_self, data_opp):
    """
    If opponent looks Template-like, predict their increased move and allocate +10 to the move
    that beats that predicted move (i.e., beats(beats(our_last_fav)) ).
    Else fallback to EV-blended elite logic.
    """
    try:
        probab = _safe_int_list(probab)

        # If opponent seems Template-like, exploit:
        if _is_template_like(data_self, data_opp, lookback=6, threshold=0.6):
            # use our last round to predict what opponent will increase
            if data_self:
                our_last = data_self[-1]
                our_last_fav = max(range(3), key=lambda j: int(our_last[j]))
                # Template will increase beats(our_last_fav). To beat that, we play beats(beats(our_last_fav))
                target_move = beats(beats(our_last_fav))  # same as (our_last_fav + 2) % 3
                inc = [0,0,0]; dec = [0,0,0]
                inc[target_move] = 10
                # choose dec from the move that is least useful now: the one that is least expected to win vs opponent recent
                opp_agg = _agg_recent(data_opp, 6)
                opp_freq = _to_freq(opp_agg)
                # expected wins: EV_R = opp_freq[2], EV_P = opp_freq[0], EV_S = opp_freq[1]
                ev = [opp_freq[2], opp_freq[0], opp_freq[1]]
                # pick worst (lowest EV) to take from; but avoid taking if that move already 0
                worst = min(range(3), key=lambda i: (ev[i], probab[i]))
                dec[worst] = 10
                # safety check
                new_probab = [probab[i] + inc[i] - dec[i] for i in range(3)]
                if any((x < 0 or x > 100) for x in new_probab) or sum(new_probab) != 100:
                    return [10,0,0], [10,0,0]
                return inc, dec

        # Fallback: EV-blended approach (like elite)
        short = _agg_recent(data_opp, 3)
        longg = _agg_recent(data_opp, 20)
        short_freq = _to_freq(short)
        long_freq = _to_freq(longg)
        blend = [0.6 * short_freq[i] + 0.4 * long_freq[i] for i in range(3)]
        ev = [blend[2], blend[0], blend[1]]  # EV_R, EV_P, EV_S
        for i in range(3):
            ev[i] += random.uniform(-0.005, 0.005)
        mx = max(ev); mn = min(ev)
        if mx - mn < 0.06:
            ev[0] += 0.02
        mean_ev = sum(ev) / 3.0
        target_weights = [max(0.0, v - mean_ev) for v in ev]
        if sum(target_weights) < 1e-6:
            opp_most = max(range(3), key=lambda i: blend[i])
            prefer = beats(opp_most)
            tw = [0.1,0.1,0.1]; tw[prefer] = 1.0
            target_weights = tw
        inc, dec = _safe_make_inc_dec(probab, target_weights)
        return inc, dec
    except Exception:
        return [10,0,0], [10,0,0]
