# AdaptiveRock.py
import random

# Global map for RPS indices (0=Rock, 1=Paper, 2=Scissor)
RPS_MAP = {"Rock": 0, "Paper": 1, "Scissor": 2}
BEATS = {0: 1, 1: 2, 2: 0}       # What BEATS the key: Paper(1) beats Rock(0)
BEATEN_BY = {0: 2, 1: 0, 2: 1} # What is BEATEN_BY the key: Rock(0) is beaten by Paper(1)

def initial_distribution():
    """
    Sets the starting probability distribution.
    Since Rock gives a bonus point, start with a high Rock probability.
    """
    # [Rock, Paper, Scissor]
    # Start heavily favouring Rock
    return [50, 30, 20] 

# Helper function to check if the proposed update is valid
# This is a modified version of the one found in Template.py
def check_valid_update(probab, increase, decrease):
    new_probab = list(probab) # Create a copy to modify
    sum_increase = sum(increase)
    sum_decrease = sum(decrease)

    if sum_increase != 10 or sum_decrease != 10:
        # Invalid sums, should be caught by simulator but good to check
        return False

    for i in range(3):
        new_probab[i] = probab[i] + increase[i] - decrease[i]
        # Check if any probability is outside the [0, 100] range
        if new_probab[i] < 0 or new_probab[i] > 100:
            return False
            
    # Sum should remain 100 if the initial probab was 100, which is guaranteed.
    # The simulator validates the final distribution.
    return True


def re_distribute(probab, data_self, data_opp):
    """
    Updates the probability distribution based on opponent's past moves.
    """
    
    # Defaults for a 'do nothing' update: net zero change
    default_increase = [10, 0, 0]
    default_decrease = [10, 0, 0]

    if not data_opp:
        # Should not happen after round 1, but safety first
        return default_increase, default_decrease

    # Get the opponent's throws from the last 20-match series
    last_opp_throws = data_opp[-1]  # [rock_count, paper_count, scissor_count]
    
    # -----------------------------------------------------
    # Analysis of Opponent's Last Round
    # -----------------------------------------------------
    
    # Find opponent's MOST and LEAST frequent throw (index 0, 1, or 2)
    opp_most_freq = max(range(3), key=lambda i: last_opp_throws[i])
    opp_least_freq = min(range(3), key=lambda i: last_opp_throws[i])

    increase = [0, 0, 0] 
    decrease = [0, 0, 0]
    
    # **Primary Strategy: Counter Opponent's Favorite**
    # Increase the move that BEATS the opponent's most frequent throw.
    increase[BEATS[opp_most_freq]] = 10
    
    # Decrease the move that LOSES to the opponent's most frequent throw.
    decrease[BEATEN_BY[opp_most_freq]] = 10

    # **Validation and Fallback**
    if check_valid_update(probab, increase, decrease):
        return increase, decrease
    
    # **Fallback Strategy: If the counter-favorite move is invalid, try to exploit their least frequent move**
    # This might happen if probab[BEATS[opp_most_freq]] is already 100, or probab[BEATEN_BY[opp_most_freq]] is 0.
    
    increase = [0, 0, 0] 
    decrease = [0, 0, 0]
    
    # Increase the move that BEATS the opponent's LEAST frequent throw.
    increase[BEATS[opp_least_freq]] = 10
    
    # Decrease the move that LOSES to the opponent's LEAST frequent throw.
    decrease[BEATEN_BY[opp_least_freq]] = 10
    
    if check_valid_update(probab, increase, decrease):
        return increase, decrease

    # **Final Fallback: Do nothing (net zero change)**
    # This ensures the strategy doesn't crash or submit an invalid distribution.
    return default_increase, default_decrease
