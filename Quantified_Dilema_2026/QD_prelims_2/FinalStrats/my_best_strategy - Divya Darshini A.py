def initial_distribution():
    return {'Rock': 33, 'Paper': 33, 'Scissor': 34}

def validate(probab, increase, decrease):
    total = 0
    for i in range(3):
        probab[i] = probab[i] + increase[i] - decrease[i]
        if probab[i] < 0 or probab[i] > 100:
            return False
        total += probab[i]
    return total == 100


def re_distribute(probab, data_self, data_opp):

    last = data_opp[-1]
    r, p, s = last
    if r >= p and r >= s:
        increase = [0, 10, 0]
        decrease = [10, 0, 0]
    elif p >= r and p >= s:
        increase = [0, 0, 10]
        decrease = [0, 10, 0]
    else:
        increase = [10, 0, 0]
        decrease = [0, 0, 10]

    if not validate(probab, increase, decrease):
        return [10, 0, 0], [10, 0, 0]

    return increase, decrease
