# EliteQuant.py
# An adaptive strategy focusing on the 2-point Rock bonus and cumulative opponent analysis.

import random

# Helper function (Self-contained for stability)
def validate(probab, inc, dec):
    """Checks if the update (probab + inc - dec) is valid (sums to 100, all values 0-100)."""
    new = [probab[i] + inc[i] - dec[i] for i in range(3)]
    return all(0 <= x <= 100 for x in new) and sum(new) == 100

def get_cumulative_throws(data_opp):
    """Calculates the opponent's total throws of [Rock, Paper, Scissor] across all rounds."""
    cumulative = [0, 0, 0]
    for round_data in data_opp:
        cumulative[0] += round_data[0] # Rock
        cumulative[1] += round_data[1] # Paper
        cumulative[2] += round_data[2] # Scissor
    return cumulative

def initial_distribution():
    """ [Rock, Paper, Scissor]. High Rock for bonus, High Scissor for rookie bots. """
    return [50, 10, 40]


def re_distribute(probab, data_self, data_opp):
    """
    Updates the distribution based on the opponent's cumulative historical play, 
    with a strong bias toward the Rock bonus.
    """
    increase = [0, 0, 0]
    decrease = [0, 0, 0]
    
    # 1. Use cumulative throws for stable prediction
    cumulative_throws = get_cumulative_throws(data_opp)
    
    if sum(cumulative_throws) == 0:
        # Fallback for round 1 (or if no throws, though unlikely past R1)
        opp_fav = 0 
    else:
        opp_fav = max(range(3), key=lambda i: cumulative_throws[i])

    # 2. Determine our optimal counter-move based on Rock Bonus Logic
    
    # Opponent favors Scissor (opp_fav = 2) -> We play Rock (2-point win)
    if opp_fav == 2: 
        target_move = 0 
        losing_move = 1 # Paper loses to Scissor
    
    # Opponent favors Rock (opp_fav = 0) -> We play Paper (1-point win)
    elif opp_fav == 0: 
        target_move = 1
        losing_move = 2 # Scissor loses to Rock

    # Opponent favors Paper (opp_fav = 1) -> We play Scissor (1-point win, rookie counter)
    else: 
        target_move = 2
        losing_move = 0 # Rock loses to Paper

    # 3. Apply the Maximum Update Budget
    
    increase[target_move] = 10 
    
    # Try to decrease the move that loses to the opponent's favorite
    if probab[losing_move] >= 10:
        decrease[losing_move] = 10
        
    else:
        # If the losing move doesn't have 10 to spare, take what we can
        decrease[losing_move] = probab[losing_move]
        
        # Take the rest from the 'other' non-target, non-losing move
        other_move = (3 - target_move - losing_move) 
        needed_from_other = 10 - decrease[losing_move]
        
        decrease[other_move] = min(needed_from_other, probab[other_move])


    # 4. Final Safety Check & Return
    if sum(increase) != 10 or sum(decrease) != 10 or not validate(probab, increase, decrease):
        # Safe fallback: no net change
        return [10, 0, 0], [10, 0, 0]
    
    return increase, decrease