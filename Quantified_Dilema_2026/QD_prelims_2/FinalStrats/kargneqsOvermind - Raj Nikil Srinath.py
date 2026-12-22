# KargneqsOvermind.py

def initial_distribution():
    return {'Rock': 34, 'Paper': 33, 'Scissor': 33}


def validate(probab, increase, decrease):
    sum = 0
    for i in range(0, 3):
        probab[i] = probab[i] + increase[i] - decrease[i]
        if (probab[i] < 0) or (probab[i] > 100):
            return False
        sum += probab[i]
    return sum == 100


def re_distribute(probab, data_self, data_opp):
    if not data_opp:
        return [10, 0, 0], [10, 0, 0]

    beats = {0: 1, 1: 2, 2: 0}
    beaten_by = {0: 2, 1: 0, 2: 1}

    last_opp = data_opp[-1]
    opp_move_counter = max(range(3), key=lambda i: last_opp[i])
    inc_counter = [0, 0, 0]
    dec_counter = [0, 0, 0]
    inc_counter[beats[opp_move_counter]] = 10
    dec_counter[beaten_by[opp_move_counter]] = 10

    n = len(data_opp)
    if n < 2:
        inc_trans = [10, 0, 0]
        dec_trans = [10, 0, 0]
    else:
        transitions = [[0, 0, 0] for _ in range(3)]
        moves = []
        for i in range(n):
            opp_move = max(range(3), key=lambda j: data_opp[i][j])
            moves.append(opp_move)
        for i in range(n - 1):
            prev_move = moves[i]
            next_move = moves[i + 1]
            transitions[prev_move][next_move] += 1
        last_move = moves[-1]
        if sum(transitions[last_move]) == 0:
            inc_trans = [10, 0, 0]
            dec_trans = [10, 0, 0]
        else:
            next_move_pred = max(range(3), key=lambda j: transitions[last_move][j])
            inc_trans = [0, 0, 0]
            dec_trans = [0, 0, 0]
            inc_trans[beats[next_move_pred]] = 10
            dec_trans[beaten_by[next_move_pred]] = 10

    increase = [(inc_counter[i] + inc_trans[i]) // 2 for i in range(3)]
    decrease = [(dec_counter[i] + dec_trans[i]) // 2 for i in range(3)]

    probab_copy = probab[:]
    if not validate(probab_copy, increase, decrease):
        return [10, 0, 0], [10, 0, 0]

    return increase, decrease
