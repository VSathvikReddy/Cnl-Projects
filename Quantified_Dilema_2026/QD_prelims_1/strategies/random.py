STRATEGY_NAME = "Random_0.4"


def init_state():
    # We don't really need state here; just return None
    return None


def decide(round_index, attendance_history, capacity, n_players, state):
    import random
    p_go = 0.4
    return 1 if random.random() < p_go else 0


def update_state(round_index, attendance_history, capacity, n_players,
                 state, my_action, my_payoff):
    # Stateless; nothing to do
    pass
