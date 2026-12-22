STRATEGY_NAME = "LinearPredictor"


def init_state():
    # store nothing; could store prediction stats if you like
    return None


def decide(round_index, attendance_history, capacity, n_players, state):
    """
    Example:
      pred = 0.5*A_{t-1} + 0.3*A_{t-2} + 0.2*A_{t-3}
      If pred < T → GO else STAY
    """
    alphas = [0.5, 0.3, 0.2]
    T = capacity * 0.9
    default_attendance = capacity

    k = len(alphas)
    pred = 0.0

    for j in range(1, k + 1):
        if len(attendance_history) >= j:
            att = attendance_history[-j]
        else:
            att = default_attendance
        pred += alphas[j - 1] * att

    return 1 if pred < T else 0


def update_state(round_index, attendance_history, capacity, n_players,
                 state, my_action, my_payoff):
    pass
