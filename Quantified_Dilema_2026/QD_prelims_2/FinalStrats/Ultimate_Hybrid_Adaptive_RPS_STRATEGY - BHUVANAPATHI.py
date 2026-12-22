import numpy as np

# ============================================================
#  STRATEGY NAME:  ULTIMATE HYBRID ADAPTIVE RPS STRATEGY
#  (Frequency + Trend + Cycle + Anti-Mirror + Entropy Control)
#  100% ML-FREE | NumPy Optimized | Competition Safe
# ============================================================


def initial_distribution():
    return {'Rock': 34, 'Paper': 33, 'Scissor': 33}


# Validate probability update (given in template)
def validate(probab, increase, decrease):
    total = 0
    for i in range(3):
        probab[i] = probab[i] + increase[i] - decrease[i]
        if probab[i] < 0 or probab[i] > 100:
            return False
        total += probab[i]
    return total == 100


# Move mapping helpers
beats = {0: 1, 1: 2, 2: 0}
loses_to = {0: 2, 1: 0, 2: 1}


def re_distribute(probab, data_self, data_opp):

    opp = np.array(data_opp)

    # ------------------------------
    # 1. Early rounds → neutral play
    # ------------------------------
    if len(opp) <= 2:
        return [4, 3, 3], [4, 3, 3]

    # ------------------------------
    # 2. Long-term opponent tendency
    # ------------------------------
    long_sum = opp.sum(axis=0)
    long_fav = int(np.argmax(long_sum))

    # ------------------------------
    # 3. Short-term trend (last 3)
    # ------------------------------
    short_sum = opp[-3:].sum(axis=0)
    short_fav = int(np.argmax(short_sum))

    # Blend long-term & short-term
    blended_fav = long_fav if long_sum[long_fav] >= short_sum[short_fav] else short_fav

    # ------------------------------
    # 4. Simple cycle detection
    # ------------------------------
    if len(opp) >= 3:
        last3 = np.argmax(opp[-3:], axis=1)
        if np.array_equal(last3, [0, 1, 2]):       # R→P→S
            blended_fav = 2
        elif np.array_equal(last3, [2, 1, 0]):     # S→P→R
            blended_fav = 0

    # ------------------------------
    # 5. Anti-mirror detection
    # ------------------------------
    if len(data_self) >= 2:
        opp_last = np.argmax(data_opp[-1])
        my_prev = np.argmax(data_self[-2])
        if opp_last == my_prev:
            blended_fav = opp_last

    # ------------------------------
    # 6. Choose move to boost & reduce
    # ------------------------------
    inc = beats[blended_fav]
    dec = loses_to[blended_fav]

    # ------------------------------
    # 7. Entropy control (avoid predictability)
    # ------------------------------
    if long_sum.max() - long_sum.min() <= 10:
        inc = (inc + 1) % 3
        dec = (dec + 1) % 3

    # ------------------------------
    # 8. Build 10/10 probability shift
    # ------------------------------
    increase = [0, 0, 0]
    decrease = [0, 0, 0]
    increase[inc] = 10
    decrease[dec] = 10

    # ------------------------------
    # 9. Validation & fallback
    # ------------------------------
    if not validate(probab.copy(), increase[:], decrease[:]):
        return [10, 0, 0], [10, 0, 0]

    return increase, decrease
