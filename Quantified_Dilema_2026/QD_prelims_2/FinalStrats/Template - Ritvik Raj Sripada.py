import random

# Sum of Probabs must be 100
def initial_distribution():
    return {'Rock': 33, 'Paper': 33, 'Scissor': 34}  # or [33,33,34]

# Your helper
def validate(probab, increase, decrease):
    sum_val = 0
    for i in range(3):
        probab[i] = probab[i] + increase[i] - decrease[i]
        if (probab[i] < 0) or (probab[i] > 100):
            return False
        sum_val += probab[i]
    return sum_val == 100

def re_distribute(probab, data_self, data_opp):  # Ignore data_opp
    # Convert to list [r, p, s]
    if isinstance(probab, dict):
        prob_list = [probab['Rock'], probab['Paper'], probab['Scissor']]
    else:
        prob_list = list(probab)

    # Find predicted move: argmax of recent self counts (last match, or current probs)
    if data_self:
        last_self = data_self[-1]  # Most recent match: [r,p,s] from 20 throws
        predicted = max(range(3), key=lambda i: last_self[i])
    else:
        predicted = max(range(3), key=lambda i: prob_list[i])

    # Possible anti-targets
    others = [i for i in range(3) if i != predicted]
    random.shuffle(others)  # Random order to pick first viable

    increase = [0, 0, 0]
    decrease = [0, 0, 0]

    for target in others:
        increase = [0, 0, 0]
        decrease = [0, 0, 0]
        increase[target] = 10
        decrease[predicted] = 10
        if validate(prob_list, increase, decrease):
            return increase, decrease

    # Fallback: safe cycle shift (paper beats rock, scissors beat paper, rock beats scissors)
    fallback_inc = [(predicted + 1) % 3]
    fallback_inc = [0, 0, 0]
    fallback_inc[(predicted + 1) % 3] = 10
    fallback_dec = [0, 0, 0]
    fallback_dec[predicted] = 10
    # Assumes fallback valid; rare edge failure uses old probab anyway
    return fallback_inc, fallback_dec

