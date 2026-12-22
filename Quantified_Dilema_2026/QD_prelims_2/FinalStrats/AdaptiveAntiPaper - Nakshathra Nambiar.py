# AdaptiveAntiPaper.py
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
    # Start with a high Rock percentage.
    return [55, 25, 20] 

# Helper function to check if the proposed update is valid
def check_valid_update(probab, increase, decrease):
    # Check if sums are correct (required by simulator)
    if sum(increase) != 10 or sum(decrease) != 10:
        return False

    new_probab = list(probab)
    for i in range(3):
        new_probab[i] = probab[i] + increase[i] - decrease[i]
        # Check if any probability is outside the [0, 100] range
        if new_probab[i] < 0 or new_probab[i] > 100:
            return False
            
    return True


def re_distribute(probab, data_self, data_opp):
    """
    Updates the probability distribution based on opponent's past moves.
    It identifies which of the opponent's moves yielded the most wins for them,
    and counters that move.
    """
    
    # Defaults for a 'do nothing' update: net zero change
    # Must sum to 10.
    default_increase = [10, 0, 0]
    default_decrease = [10, 0, 0]

    if not data_opp:
        return default_increase, default_decrease

    # Get the opponent's throws from the last 20-match series
    # last_opp_throws = [rock_count, paper_count, scissor_count]
    last_opp_throws = data_opp[-1]  
    
    # -----------------------------------------------------
    # Analysis of Opponent's Effectiveness
    # -----------------------------------------------------

    # Calculate how many times each of our moves was played in the last round
    # last_self_throws = [rock_count, paper_count, scissor_count]
    last_self_throws = data_self[-1]

    # Opponent's win count for each of *their* throws in the 20 matches.
    # Opponent's Paper (1) wins against our Rock (0)
    # Opponent's Scissor (2) wins against our Paper (1)
    # Opponent's Rock (0) wins against our Scissor (2)
    
    # Example: Opponent's Paper wins = last_self_throws[0] (our Rock count)
    opp_wins_by_move = [
        last_self_throws[2], # Opponent's Rock wins vs. our Scissor (index 2)
        last_self_throws[0], # Opponent's Paper wins vs. our Rock (index 0)
        last_self_throws[1]  # Opponent's Scissor wins vs. our Paper (index 1)
    ]
    
    # Find the move (index 0, 1, or 2) that was most successful for the opponent
    opp_most_winning_move = max(range(3), key=lambda i: opp_wins_by_move[i])

    increase = [0, 0, 0] 
    decrease = [0, 0, 0]
    
    # **Primary Strategy: Counter Opponent's Most Successful Move**
    # We should increase the probability of the move that BEATS the opponent's most successful move.
    # E.g., if Opponent's Paper (1) won the most, we increase our Scissor (2) (since BEATS[1] = 2)
    increase[BEATS[opp_most_winning_move]] = 10
    
    # We should decrease the probability of the move that LOSES to the opponent's most successful move.
    # E.g., if Opponent's Paper (1) won the most, we decrease our Rock (0) (since BEATEN_BY[1] = 0)
    decrease[BEATEN_BY[opp_most_winning_move]] = 10

    # **Validation and Fallback**
    if check_valid_update(probab, increase, decrease):
        return increase, decrease
    
    # **Fallback Strategy: If the counter-winning-move is invalid, default to favoring Rock and countering Paper**
    # This is a safe move that exploits the game's bias.
    increase = [10, 0, 0] # Increase Rock
    decrease = [0, 10, 0] # Decrease Paper (since Paper beats Rock)

    if check_valid_update(probab, increase, decrease):
        return increase, decrease

    # **Final Fallback: Do nothing (net zero change)**
    return default_increase, default_decrease
