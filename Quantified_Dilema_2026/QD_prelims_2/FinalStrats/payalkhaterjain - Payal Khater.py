# ============================================================
#   ADAPTIVE CYCLE PRESSURE RPS STRATEGY (Python 3.10)
# ============================================================
STRATEGY_NAME = "Adaptive_Pressure"

# ------------ INITIAL DISTRIBUTION --------------------------
def initial_distribution():
    
    return {'Rock': 36, 'Paper': 32, 'Scissor': 32}

# Utility
def validate(probab, inc, dec):
    total = 0
    for i in range(3):
        probab[i] = probab[i] + inc[i] - dec[i]
        if probab[i] < 0 or probab[i] > 100:
            return False
        total += probab[i]
    return total == 100

def re_distribute(probab, data_self, data_opp):

    if len(data_opp) < 2:
        return [4, 3, 3], [4, 3, 3]   

    last = data_opp[-1]
    prev = data_opp[-2]

    # ---------------- MOMENTUM ANALYSIS --------------------
    momentum = [
        last[0] - prev[0],   
        last[1] - prev[1],   
        last[2] - prev[2]    
    ]

    trend_move = max(range(3), key=lambda i: momentum[i])

    if momentum[trend_move] <= 0:
        totals = [sum(r[i] for r in data_opp) for i in range(3)]
        trend_move = max(range(3), key=lambda i: totals[i])

    # ---------------- COUNTERING LOGIC ---------------------
    beats = {0: 1, 1: 2, 2: 0}
    loses = {0: 2, 1: 0, 2: 1}
    increase = [0, 0, 0]
    decrease = [0, 0, 0]
    increase[beats[trend_move]] += 7

    if len(data_opp) >= 6:
        last6 = data_opp[-6:]
        flatten = [sum(r[i] for r in last6) for i in range(3)]
        if max(flatten) - min(flatten) < 10:  
            increase[0] += 3   
    decrease[loses[trend_move]] = 10

    if not validate(probab.copy(), increase.copy(), decrease.copy()):
        return [10, 0, 0], [10, 0, 0]

    return increase, decrease
