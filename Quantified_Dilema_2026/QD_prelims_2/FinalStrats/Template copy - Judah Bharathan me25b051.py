
def A_initial_distribution():
    return {'Rock': 33, 'Paper': 33, 'Scissor': 34}

def A_validate(probab, increase, decrease):
    s = 0
    for i in range(3):
        probab[i] = probab[i] + increase[i] - decrease[i]
        if probab[i] < 0 or probab[i] > 100:
            return False
        s += probab[i]
    return s == 100

def A_re_distribute(probab, data_self, data_opp):
    last_opp = data_opp[-1]
    r, p, s = last_opp

    opp_fav = max(range(3), key=lambda i: last_opp[i])

    beats = {0: 1, 1: 2, 2: 0}
    beaten_by = {0: 2, 1: 0, 2: 1}

    increase = [0, 0, 0]
    decrease = [0, 0, 0]

    win_move = beats[opp_fav]
    lose_move = beaten_by[opp_fav]

    increase[win_move] = 10

    if probab[lose_move] < 10:
        alt_move = ({0,1,2} - {win_move, lose_move}).pop()
        decrease[alt_move] = 7
        increase[win_move] = 7
    else:
        decrease[lose_move] = 10

    if not A_validate(probab[:], increase[:], decrease[:]):
        return [10,0,0], [10,0,0]

    return increase, decrease

def B_initial_distribution():
    return {'Rock': 34, 'Paper': 33, 'Scissor': 33}

def B_validate(probab, increase, decrease):
    total = 0
    for i in range(3):
        probab[i] = probab[i] + increase[i] - decrease[i]
        if probab[i] < 0 or probab[i] > 100:
            return False
        total += probab[i]
    return total == 100

def B_re_distribute(probab, data_self, data_opp):
    if len(data_opp) < 2:
        return [0,0,0],[0,0,0]

    last = data_opp[-1]
    prev = data_opp[-2]

    def norm(v):
        s = sum(v) if sum(v) > 0 else 1
        return [v[i]/s for i in range(3)]

    q_last = norm(last)
    q_prev = norm(prev)

    q_pred = [q_last[i] + (q_last[i] - q_prev[i]) for i in range(3)]
    sm = sum(q_pred)
    if sm <= 0:
        q_pred = [1/3, 1/3, 1/3]
    else:
        q_pred = [x/sm for x in q_pred]

    EV_R = 2*q_pred[2]
    EV_P = q_pred[0]
    EV_S = q_pred[1]

    scores = [EV_R, EV_P, EV_S]
    best = max(range(3), key=lambda i: scores[i])
    worst = min(range(3), key=lambda i: scores[i])

    increase = [0,0,0]
    decrease = [0,0,0]
    increase[best] = 10
    decrease[worst] = 10

    if not B_validate(probab[:], increase[:], decrease[:]):
        return [10,0,0], [10,0,0]
    return increase, decrease


C_state = {"mode": "B"}


def get_last_move(data):
    if len(data) < 2:
        return None
    prev = data[-2]
    curr = data[-1]
    diff = [curr[i] - prev[i] for i in range(3)]
    if max(diff) <= 0:
        return None
    return diff.index(max(diff))


def evaluate_last_round(data_self, data_opp):
    my_move = get_last_move(data_self)
    opp_move = get_last_move(data_opp)
    if my_move is None or opp_move is None:
        return 0

    if (my_move - opp_move) % 3 == 1:
        return +1
    elif my_move == opp_move:
        return 0
    else:
        return -1


def initial_distribution():
    C_state["history"] = []
    return B_initial_distribution()


def re_distribute(probab, data_self, data_opp):
    if len(data_self) >= 2:
        outcome = evaluate_last_round(data_self, data_opp)
        C_state["history"].append(outcome)

    round_number = len(C_state["history"])

    if C_state["mode"] == "B" and round_number > 40:
        wins = sum(1 for x in C_state["history"] if x == 1)
        total = len(C_state["history"])
        if total > 0 and wins / total < 0.4:
            C_state["mode"] = "A"

    if C_state["mode"] == "A":
        return A_re_distribute(probab, data_self, data_opp)
    else:
        return B_re_distribute(probab, data_self, data_opp)
