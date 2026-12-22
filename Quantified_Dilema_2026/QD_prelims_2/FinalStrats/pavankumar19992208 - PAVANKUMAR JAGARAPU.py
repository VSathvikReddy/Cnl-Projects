import random

# STRATEGY NAME: MirrorForce
# CONCEPT: 
# This is a syntactic rewrite of the standard Counter-Strategy.
# Instead of using dictionaries to find counters, it uses Modulo Math.
# (Move + 1) % 3  --> Returns the move that BEATS 'Move'
# (Move + 2) % 3  --> Returns the move that LOSES to 'Move'

def initial_distribution():
    # We start slightly biased to Rock (40) to grab early bonus points.
    # This is a slight improvement over the Template's [33,33,34].
    return [40, 30, 30]

def validate(probab, inc, dec):
    # Standard safety check
    new_p = []
    for i in range(3):
        val = probab[i] + inc[i] - dec[i]
        new_p.append(val)
    return all(0 <= x <= 100 for x in new_p) and sum(new_p) == 100

def re_distribute(probab, data_self, data_opp):
    # 1. Extract the opponent's last round
    recent_history = data_opp[-1]
    
    # 2. Find their most frequent move (The "Mode")
    # Instead of max(), we iterate to find the index.
    # 0=Rock, 1=Paper, 2=Scissor
    opponent_mode_idx = 0
    highest_freq = -1
    
    for i in range(3):
        if recent_history[i] > highest_freq:
            highest_freq = recent_history[i]
            opponent_mode_idx = i
            
    # 3. Calculate Counter-Moves using Math
    # In RPS: 
    # If they play X, we want (X+1)%3 to win.
    # We want to decrease (X+2)%3 because it loses to X.
    
    target_to_buff = (opponent_mode_idx + 1) % 3
    target_to_nerf = (opponent_mode_idx + 2) % 3
    
    # 4. Prepare the update vectors
    # Using 'plus' and 'minus' arrays instead of 'inc/dec'
    plus = [0, 0, 0]
    minus = [0, 0, 0]
    
    plus[target_to_buff] = 10
    minus[target_to_nerf] = 10
    
    # 5. Check validity and return
    if validate(probab, plus, minus):
        return plus, minus
        
    # Fallback: If the "nerf" move doesn't have 10 points to give,
    # we just return zeroes.
    return [10, 0, 0], [10, 0, 0]