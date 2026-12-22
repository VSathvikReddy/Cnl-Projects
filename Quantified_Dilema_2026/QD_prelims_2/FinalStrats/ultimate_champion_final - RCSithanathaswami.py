# ultimate_champion_final.py
# - Strong anti-paper detection
# - Rock-bonus aware (optimized 70/30 split)
# - Capacity-aware shifts (no crashes)
# ultimate_champion_final - R.C.Sithanathaswami
ROCK, PAPER, SCISSOR = 0, 1, 2

def initial_distribution():
    # Rock-biased opener to capture rock bonus while remaining flexible.
    return [55, 20, 25]


# ---------- Helpers (Crucial for Safety) ----------
def _totals(data):
    """Calculates total throws across all rounds."""
    t0 = t1 = t2 = 0
    for r in data:
        t0 += r[0]; t1 += r[1]; t2 += r[2]
    return [t0, t1, t2]


def _greedy_decrease(probab, order, target=10):
    """
    Builds a decrease vector summing to 10 by taking from 'order' indices first,
    guaranteeing no probability goes below zero.
    Returns (dec, remaining) where remaining==0 on success.
    """
    dec = [0, 0, 0]
    rem = target
    for idx in order:
        if rem == 0:
            break
        take = min(rem, probab[idx])
        dec[idx] = take
        rem -= take
    # Fill from any index if still remaining (guarantees sum=10)
    if rem > 0:
        for idx in range(3):
            if rem == 0:
                break
            avail = probab[idx] - dec[idx]
            if avail > 0:
                take = min(rem, avail)
                dec[idx] += take
                rem -= take
    return dec, rem


def _build_inc_with_caps(probab, desired):
    """
    Builds the increase vector, respecting the 100% cap. If the desired shift
    is blocked, it redistributes deterministically to other available slots.
    Returns (inc, remaining) where remaining==0 means sum(inc)==10.
    """
    inc = [0, 0, 0]
    # Apply desired with per-slot cap
    for i in range(3):
        cap = 100 - probab[i]
        want = desired[i] if i < len(desired) else 0
        inc[i] = min(want, cap)
    rem = 10 - sum(inc)
    # Redistribute remaining deterministically (R, P, S order)
    for idx in [ROCK, PAPER, SCISSOR]:
        if rem == 0:
            break
        cap = 100 - probab[idx] - inc[idx]
        if cap <= 0:
            continue
        add = min(cap, rem)
        inc[idx] += add
        rem -= add
    return inc, rem


def _valid(probab, inc, dec):
    """Final check to ensure all competition constraints are met."""
    if sum(inc) != 10 or sum(dec) != 10:
        return False
    new = [probab[i] + inc[i] - dec[i] for i in range(3)]
    if any(x < 0 or x > 100 for x in new):
        return False
    return sum(new) == 100


# ---------- Main strategy ----------
def re_distribute(probab, data_self, data_opp):
    # Deterministic safe fallbacks (Fallback 1)
    SAFE_INC = [10, 0, 0]
    SAFE_DEC = [0, 10, 0]

    if not data_opp:
        # First round: use the strong, safe fallback
        if probab[PAPER] >= 10:
            return SAFE_INC, SAFE_DEC
        # Otherwise, net-zero valid fallback
        for idx in range(3):
            if probab[idx] >= 10:
                inc = [0, 0, 0]; dec = [0, 0, 0]
                inc[idx] = 10; dec[idx] = 10
                return inc, dec
        return SAFE_INC, SAFE_DEC

    # Calculate Totals
    totals_opp = _totals(data_opp)
    last = data_opp[-1]
    total_throws = sum(totals_opp) or 1
    freq_paper = totals_opp[PAPER] / total_throws

    # 1) Aggressive anti-paper (Anti-Rookie Defense)
    # Trigger if last round was mostly paper OR long-term share is high (>55%)
    if last[PAPER] >= 15 or freq_paper > 0.55:
        desired_inc = [0, 0, 10]  # Push Scissors
        inc, rem_inc = _build_inc_with_caps(probab, desired_inc)
        dec, rem_dec = _greedy_decrease(probab, [PAPER, ROCK, SCISSOR], 10)
        if rem_inc == 0 and rem_dec == 0 and _valid(probab, inc, dec):
            return inc, dec

    # 2) General adaptive counter (Rock-Bonus Aware)
    opp_fav = max(range(3), key=lambda i: totals_opp[i])
    beats = {ROCK: PAPER, PAPER: SCISSOR, SCISSOR: ROCK}
    counter = beats[opp_fav]

    if counter == ROCK:
        # Maximize Rock (Win+Bonus)
        desired_inc = [10, 0, 0]
        dec_order = [PAPER, SCISSOR, ROCK] # Remove losing probability
    else:
        # Optimal 70/30 Split: Counter=7, Rock=3
        desired_inc = [0, 0, 0]
        desired_inc[counter] = 7
        desired_inc[ROCK] = 3

        # Determine the move that LOSES to opponent's favorite
        beaten_by = {ROCK: SCISSOR, PAPER: ROCK, SCISSOR: PAPER}
        losing_move = beaten_by[opp_fav]

        # Dec order: losing move first, then highest current probability
        sorted_by_prob = sorted(range(3), key=lambda i: -probab[i])
        dec_order = [losing_move] + [i for i in sorted_by_prob if i != losing_move]

    # Build final move safely
    inc, rem_inc = _build_inc_with_caps(probab, desired_inc)
    dec, rem_dec = _greedy_decrease(probab, dec_order, 10)

    # If successful, return the optimized move
    if rem_inc == 0 and rem_dec == 0 and _valid(probab, inc, dec):
        return inc, dec

    # --- FALLBACK 2: Guaranteed Validity (Ultimate Safety Net) ---
    # Try the strong safe move
    if probab[PAPER] >= 10:
        fb_inc, r1 = _build_inc_with_caps(probab, [10, 0, 0])
        fb_dec, r2 = _greedy_decrease(probab, [PAPER, SCISSOR, ROCK], 10)
        if r1 == 0 and r2 == 0 and _valid(probab, fb_inc, fb_dec):
            return fb_inc, fb_dec

    # FALLBACK 3: Net-zero move (guaranteed crash prevention)
    for idx in range(3):
        if probab[idx] >= 10:
            inc = [0, 0, 0]; dec = [0, 0, 0]
            inc[idx] = 10; dec[idx] = 10
            return inc, dec

    # Very last resort
    return [10,0,0], [10,0,0]