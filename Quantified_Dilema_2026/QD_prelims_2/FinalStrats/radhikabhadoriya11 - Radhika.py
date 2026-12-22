# radhikabhadoriya11.py

def initial_distribution():
    # Must return a LIST, not dict
    # Order: [Rock, Paper, Scissor]
    return [33, 33, 34]


def re_distribute(probab, data_self, data_opp):

    # If no history, do nothing safely
    if not data_opp:
        return [10, 0, 0], [10, 0, 0]

    last_opp = data_opp[-1]   # [rocks, papers, scissors]

    # Identify opponent's most used move
    opp_fav = max(range(3), key=lambda i: last_opp[i])

    # Move relationships
    # 0:Rock, 1:Paper, 2:Scissor
    beats = {0: 1, 1: 2, 2: 0}
    loses = {0: 2, 1: 0, 2: 1}

    increase = [0, 0, 0]
    decrease = [0, 0, 0]

    increase[beats[opp_fav]] = 10
    decrease[loses[opp_fav]] = 10

    # Safety check without mutating probab
    for i in range(3):
        new_val = probab[i] + increase[i] - decrease[i]
        if new_val < 0 or new_val > 100:
            return [10, 0, 0], [10, 0, 0]

    return increase, decrease
