# markov_start_paper.py
import math
import random
from typing import Any, List, Sequence, Tuple

STRATEGY_NAME = "MarkovStartPaper"

def initial_distribution():
    """
    Start with Paper-heavy distribution as requested.
    0 = Rock, 1 = Paper, 2 = Scissor
    """
    # paper 100% to start
    return {'Rock': 0, 'Paper': 100, 'Scissor': 0}

# -------------------------
# Helpers (internal)
# -------------------------
def _argmax_index(arr):
    return max(range(len(arr)), key=lambda i: arr[i])

def _ensure_valid_int_probs(p: Sequence[float]) -> List[int]:
    vals = list(p)
    s = sum(vals)
    if s <= 1.1:
        vals = [v * 100.0 for v in vals]
    floored = [int(math.floor(v)) for v in vals]
    remainder = 100 - sum(floored)
    fracs = [v - f for v, f in zip(vals, floored)]
    order = sorted(range(3), key=lambda i: fracs[i], reverse=True)
    i = 0
    while remainder > 0:
        floored[order[i % 3]] += 1
        remainder -= 1
        i += 1
    while sum(floored) < 100:
        floored[0] += 1
    while sum(floored) > 100:
        for k in range(3):
            if floored[k] > 0:
                floored[k] -= 1
                break
    return [int(x) for x in floored]

def _scale_to_sum_ten(pos_list):
    s = sum(pos_list)
    if s <= 0:
        return [0, 0, 0]
    raw = [(x / s) * 10.0 for x in pos_list]
    floored = [int(math.floor(x)) for x in raw]
    rem = 10 - sum(floored)
    fracs = [raw[i] - floored[i] for i in range(3)]
    order = sorted(range(3), key=lambda i: fracs[i], reverse=True)
    idx = 0
    while rem > 0:
        floored[order[idx % 3]] += 1
        rem -= 1
        idx += 1
    return floored

# -------------------------
# Core: re_distribute
# -------------------------
def re_distribute(probab, data_self, data_opp):
    """
    probab: current distribution (dict or list)
    data_opp: list of rounds where each round is [rock_count, paper_count, scissor_count]
    Returns: (increase, decrease) each lists summing to 10
    """

    # parse probab into [R,P,S]
    if isinstance(probab, dict):
        old = [int(probab.get('Rock', 0)), int(probab.get('Paper', 0)), int(probab.get('Scissor', 0))]
    else:
        old = [int(probab[0]), int(probab[1]), int(probab[2])]

    # if no history, start by moving 10 to Scissors from Paper (exploit paper bots quickly)
    if not data_opp or len(data_opp) == 0:
        inc = [0, 0, 10]
        dec = [0, 10, 0]
        return inc, dec

    # Build dominant-state sequence and accumulate avg distributions per dominant
    S_states = 3
    dominant_seq = []
    state_counts = [0.0] * S_states
    accum = [[0.0, 0.0, 0.0] for _ in range(S_states)]

    for round_vec in data_opp:
        if isinstance(round_vec, dict):
            r = float(round_vec.get('Rock', 0.0))
            p = float(round_vec.get('Paper', 0.0))
            s = float(round_vec.get('Scissor', 0.0))
        else:
            try:
                r = float(round_vec[0]); p = float(round_vec[1]); s = float(round_vec[2])
            except Exception:
                continue
        total = r + p + s
        if total <= 0:
            qr, qp, qs = 1.0/3.0, 1.0/3.0, 1.0/3.0
        else:
            qr, qp, qs = r/total, p/total, s/total

        dominant = _argmax_index([r, p, s])
        dominant_seq.append(dominant)
        state_counts[dominant] += 1.0
        accum[dominant][0] += qr
        accum[dominant][1] += qp
        accum[dominant][2] += qs

    if len(dominant_seq) < 1:
        inc = [0, 0, 10]; dec = [0, 10, 0]
        return inc, dec

    avg_dist = []
    for s_idx in range(S_states):
        cnt = state_counts[s_idx]
        if cnt <= 0:
            total_all = sum(state_counts)
            if total_all <= 0:
                avg_dist.append([1/3.0, 1/3.0, 1/3.0])
            else:
                g0 = sum(accum[k][0] for k in range(S_states)) / total_all
                g1 = sum(accum[k][1] for k in range(S_states)) / total_all
                g2 = sum(accum[k][2] for k in range(S_states)) / total_all
                avg_dist.append([g0, g1, g2])
        else:
            avg_dist.append([accum[s_idx][0] / cnt, accum[s_idx][1] / cnt, accum[s_idx][2] / cnt])

    trans = [[0.0 for _ in range(S_states)] for _ in range(S_states)]
    for i in range(len(dominant_seq) - 1):
        a = dominant_seq[i]; b = dominant_seq[i+1]
        trans[a][b] += 1.0

    if sum(sum(row) for row in trans) == 0.0:
        last = data_opp[-1]
        if isinstance(last, dict):
            lr = float(last.get('Rock', 0.0)); lp = float(last.get('Paper', 0.0)); ls = float(last.get('Scissor', 0.0))
        else:
            try:
                lr = float(last[0]); lp = float(last[1]); ls = float(last[2])
            except Exception:
                lr = lp = ls = 1.0
        ttot = lr + lp + ls
        if ttot <= 0:
            pred = [1/3.0, 1/3.0, 1/3.0]
        else:
            pred = [lr/ttot, lp/ttot, ls/ttot]
    else:
        alpha = 1.0
        trans_prob = []
        for a in range(S_states):
            row = trans[a]
            denom = sum(row) + alpha * S_states
            if denom <= 0:
                trans_prob.append([1.0/S_states]*S_states)
            else:
                trans_prob.append([ (row[b] + alpha) / denom for b in range(S_states) ])
        current_dom = dominant_seq[-1]
        pred_dom_probs = trans_prob[current_dom]
        pred = [0.0, 0.0, 0.0]
        for h in range(S_states):
            for k in range(3):
                pred[k] += pred_dom_probs[h] * avg_dist[h][k]

    qR, qP, qS = pred[0], pred[1], pred[2]

    # expected payoffs
    E_R = 2.0 * qS
    E_P = 1.0 * qR
    E_S = 1.0 * qP

    eps = 1e-6
    weights = [max(E_R, eps), max(E_P, eps), max(E_S, eps)]
    explore = 0.02
    sum_w = sum(weights)
    desired_frac = [(1.0 - explore) * (w / sum_w) + explore * (1.0 / 3.0) for w in weights]
    desired_pct_float = [100.0 * f for f in desired_frac]
    desired_int = _ensure_valid_int_probs(desired_pct_float)

    deltas = [desired_int[i] - old[i] for i in range(3)]
    pos = [d if d > 0 else 0 for d in deltas]
    neg = [-d if d < 0 else 0 for d in deltas]

    sum_pos = sum(pos)
    sum_neg = sum(neg)

    if sum_pos <= 0:
        best = _argmax_index(weights)
        inc = [0, 0, 0]; inc[best] = 10
    else:
        inc = _scale_to_sum_ten(pos)

    if sum_neg <= 0:
        worst = min(range(3), key=lambda i: weights[i])
        dec = [0, 0, 0]; dec[worst] = 10
    else:
        dec = _scale_to_sum_ten(neg)

    tentative = [old[i] + inc[i] - dec[i] for i in range(3)]
    tentative = _ensure_valid_int_probs(tentative)

    ok = True
    for t in tentative:
        if t < 0 or t > 100:
            ok = False
    if sum(tentative) != 100:
        ok = False

    if not ok:
        last = data_opp[-1]
        if isinstance(last, dict):
            lr = float(last.get('Rock', 0.0)); lp = float(last.get('Paper', 0.0)); ls = float(last.get('Scissor', 0.0))
        else:
            try:
                lr = float(last[0]); lp = float(last[1]); ls = float(last[2])
            except Exception:
                lr = lp = ls = 1.0
        fav = _argmax_index([lr, lp, ls])
        beats = {0:1,1:2,2:0}
        beaten_by = {0:2,1:0,2:1}
        inc = [0,0,0]; dec = [0,0,0]
        inc[beats[fav]] = 10
        dec[beaten_by[fav]] = 10
        return inc, dec

    return inc, dec
