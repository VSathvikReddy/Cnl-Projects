import math

def initial_distribution():
    return {'Rock': 30, 'Paper': 20, 'Scissor': 50}

def _valid(prob, inc, dec):
    if sum(inc)!=10 or sum(dec)!=10:
        return False
    new = [prob[i] + inc[i] - dec[i] for i in range(3)]
    return all(0 <= x <= 100 for x in new) and sum(new)==100

def _scale_to_10(lst):
    if not any(lst):
        return [10,0,0]
    total = sum(lst)
    raw = [x/total*10 for x in lst]
    base = [int(math.floor(x)) for x in raw]
    rem = 10 - sum(base)
    fracs = [(i, raw[i] - base[i]) for i in range(3)]
    fracs.sort(key=lambda x: -x[1])
    idx = 0
    while rem > 0:
        base[fracs[idx % 3][0]] += 1
        idx += 1
        rem -= 1
    return base

def re_distribute(probab, data_self, data_opp):
    try:
        prob = [probab[0], probab[1], probab[2]]
    except:
        prob = [33,33,34]

    # --- 1) Compute opponent distribution (last 5 rounds) ---
    recent = data_opp[-5:] if data_opp else []
    agg = [0,0,0]
    for r in recent:
        if isinstance(r, (list,tuple)) and len(r)==3:
            agg[0]+=r[0]; agg[1]+=r[1]; agg[2]+=r[2]
    s = sum(agg)

    if s == 0:
        inc, dec = [10,0,0], [10,0,0]
        return inc, dec

    rock_frac = agg[0]/s
    paper_frac = agg[1]/s
    scissor_frac = agg[2]/s

    # --- 2) Hard counter paper-heavy bots ---
    if paper_frac > 0.55:
        inc = [0,0,10]
        dec = [0,10,0]
        if _valid(prob,inc,dec):
            return inc, dec

    # --- 3) If opponent plays many scissors, go rock (rock gives bonus) ---
    if scissor_frac > 0.35:
        inc = [10,0,0]
        dec = [0,10,0]
        if _valid(prob,inc,dec):
            return inc, dec

    # --- 4) Expected-value fallback (rock bonus considered) ---
    ev = [
        2 * scissor_frac,  # rock value
        rock_frac,         # paper value
        paper_frac         # scissors value
    ]

    best = max(range(3), key=lambda i: ev[i])
    second = sorted(range(3), key=lambda i: ev[i], reverse=True)[1]

    target = [5,5,5]
    target[best] = 80
    target[second] = 15

    t_int = [int(x) for x in target]
    rem = 100 - sum(t_int)
    fr = [(i, target[i] - t_int[i]) for i in range(3)]
    fr.sort(key=lambda x: -x[1])
    idx = 0
    while rem > 0:
        t_int[fr[idx % 3][0]] += 1
        idx += 1
        rem -= 1

    desired = [t_int[i] - prob[i] for i in range(3)]
    inc_des = [d if d > 0 else 0 for d in desired]
    dec_des = [-d if d < 0 else 0 for d in desired]

    inc = _scale_to_10(inc_des)
    dec = _scale_to_10(dec_des)
    if _valid(prob,inc,dec):
        return inc, dec

    return [10,0,0], [10,0,0]
