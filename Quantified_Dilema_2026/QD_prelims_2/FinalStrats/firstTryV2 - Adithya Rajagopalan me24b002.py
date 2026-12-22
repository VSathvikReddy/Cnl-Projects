def initial_distribution():
    return [60, 20, 20]

def re_distribute(probab, data_self, data_opp):
    if not data_opp:
        return [10, 0, 0], [0, 0, 10]

    window = data_opp[-5:] if len(data_opp) >= 5 else data_opp

    opp_R = sum(r[0] for r in window)
    opp_P = sum(r[1] for r in window)
    opp_S = sum(r[2] for r in window)
    total = opp_R + opp_P + opp_S

    if total == 0:
        target = [70, 15, 15]
    else:
        pR = opp_R / total
        pP = opp_P / total
        pS = opp_S / total

        if pP > max(pR, pS):
            target = [20, 20, 60]
        elif pR > max(pP, pS):
            target = [20, 60, 20]
        elif pS > max(pR, pP):
            target = [60, 20, 20]
        else:
            target = [50, 25, 25]

    increase = [0, 0, 0]
    decrease = [0, 0, 0]

    diff = [target[i] - probab[i] for i in range(3)]
    inc_list = [i for i in range(3) if diff[i] > 0]
    dec_list = [i for i in range(3) if diff[i] < 0]

    inc_points = 10
    for i in inc_list:
        amount = min(abs(diff[i]), inc_points // len(inc_list))
        increase[i] = amount

    dec_points = 10
    for i in dec_list:
        amount = min(abs(diff[i]), dec_points // len(dec_list))
        decrease[i] = amount

    while sum(increase) < 10:
        increase[0] += 1
    while sum(decrease) < 10:
        decrease[0] += 1

    return increase, decrease
