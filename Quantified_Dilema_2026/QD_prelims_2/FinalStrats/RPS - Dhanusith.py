def initial_distribution():
    return [0, 100, 0]

def re_distribute(prob, me, opp):
    weak = opp.index(min(opp))

    if weak == 0:
        mine = [60, 40, 0]
    elif weak == 1:
        mine = [0, 60, 40]
    else:
        mine = [40, 0, 60]

    strong = opp.index(max(opp))
    if strong == 0:
        prediction = [70, 30, 0]
    elif strong == 1:
        prediction = [0, 70, 30]
    else:
        prediction = [30, 0, 70]

    return mine, prediction