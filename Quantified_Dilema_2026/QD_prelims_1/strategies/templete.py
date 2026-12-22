STRATEGY_NAME = "YourStrategyName"

def init_state():
    """
    Return anything you want to store across rounds.
    Example: counters, averages, predictions, custom objects, etc.
    """
    return {
        "example_counter": 0
    }

def decide(round_index, attendance_history, capacity, n_players, state):
    """
    Decide whether to GO (1) or STAY (0).

    Parameters:
        round_index (int): current round number
        attendance_history (list[int]): attendance from previous rounds
        capacity (int): bar capacity
        n_players (int): total number of strategies
        state (any): whatever init_state returned (modifiable)

    Return:
        1 to GO, 0 to STAY
    """
    # --- Your logic here ---
    return 1

def update_state(round_index, attendance_history, capacity, n_players,
                 state, my_action, my_payoff):
    """
    Called after each round.
    Use this to update memory / state.
    """
    state["example_counter"] += 1
