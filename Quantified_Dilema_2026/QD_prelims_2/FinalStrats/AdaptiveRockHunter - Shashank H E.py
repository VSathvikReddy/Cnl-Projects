# strategies/AdaptiveRockHunter.py

# ==============================================================================
# 1. INITIAL DISTRIBUTION
# ==============================================================================

# Sum of Probabs must be 100. Convention: [Rock%, Paper%, Scissor%]
def initial_distribution():
    """
    Sets the starting probability distribution [R, P, S].
    Starts with a strong bias towards Rock (for the +1 bonus point) 
    but includes a buffer of Paper (30%) to counter opponents who start with Rock 
    and to tie the Paper-always rookie bots.
    """
    # [Rock, Paper, Scissor]
    return [50, 30, 20] 


# ==============================================================================
# 2. REDISTRIBUTION LOGIC (The core of the strategy)
# ==============================================================================

# probab: current probability distribution [r, p, s]
# data_self: list of past rounds (self throws)
# data_opp: list of past rounds (opponent throws)
# RETURN: (increase, decrease), where sum(increase)=10 and sum(decrease)=10
def re_distribute(probab, data_self, data_opp):
    """
    Updates the distribution by finding the opponent's most frequent move 
    in the last round (statistical prediction) and shifting the maximum 
    allowed weight (10/10) to the counter-move.
    """
    # Convention: 0:Rock, 1:Paper, 2:Scissor
    
    # Define relationships: 
    # (Move) -> (Move that beats it)
    beats = {0: 1, 1: 2, 2: 0}       
    # (Move) -> (Move that is beaten by it)
    beaten_by = {0: 2, 1: 0, 2: 1}   

    # --- Analysis of Last Round ---
    
    # data_opp[-1] is [Rock_count, Paper_count, Scissor_count] from the last 20 matches
    last_opp = data_opp[-1]  
    
    # Find opponent's favorite (most frequent throw). 
    # max() returns the index (0, 1, or 2) with the highest count.
    opp_fav = max(range(3), key=lambda i: last_opp[i]) 

    # --- Determining the 10/10 Shift ---

    # The move we should increase (to beat opp_fav)
    counter_move = beats[opp_fav]
    # The move that loses to opp_fav (and should be decreased)
    weak_move = beaten_by[opp_fav]

    increase = [0, 0, 0]
    decrease = [0, 0, 0]

    # Propose the maximum aggressive shift:
    increase[counter_move] = 10
    decrease[weak_move] = 10

    # --- Constraint Check ---

    # The change is invalid if it causes any probability to become negative.
    # This only happens if probab[weak_move] < 10 since we are decreasing by exactly 10.
    if probab[weak_move] < 10:
        # Invalid change. Return a safe, neutral change (e.g., +10R, -10R).
        # This results in a net change of 0, preserving the current 'probab' safely.
        return [10, 0, 0], [10, 0, 0]
    
    # If the shift is valid, execute the reactive move
    return increase, decrease