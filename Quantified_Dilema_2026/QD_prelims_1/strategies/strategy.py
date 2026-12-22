STRATEGY_NAME = "Threshold_10"


def init_state():
    return None


def decide(round_index, attendance_history, capacity, n_players, state):
    """
    Go if last attendance < threshold, else stay.
    First round: always go.
    """
    threshold = 10

    if not attendance_history:
        return 1  # no info yet → try going

    last_att = attendance_history[-1]
    return 1 if last_att < threshold else 0


def update_state(round_index, attendance_history, capacity, n_players,
                 state, my_action, my_payoff):
    pass
