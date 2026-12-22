# strategies/quant_bot.py
import random

def initial_distribution():
    # Start with a focus on Rock (for bonus) and Paper (to counter Rock-heavy bots)
    return [40, 35, 25]  # Rock, Paper, Scissors

def validate(probab, inc, dec):
    """Validate if the new distribution is valid"""
    new = [probab[i] + inc[i] - dec[i] for i in range(3)]
    return all(0 <= x <= 100 for x in new) and sum(new) == 100

def re_distribute(probab, data_self, data_opp):
    """
    Adaptive strategy based on opponent's history
    """
    if not data_opp:
        # First round, make a conservative adjustment
        return [5, 5, 0], [0, 0, 10]  # Shift from Scissors to Rock/Paper
    
    # Analyze opponent's entire history
    total_opp = [0, 0, 0]
    for round_data in data_opp:
        total_opp[0] += round_data[0]  # Rock
        total_opp[1] += round_data[1]  # Paper
        total_opp[2] += round_data[2]  # Scissors
    
    # Calculate percentages
    total = sum(total_opp)
    if total == 0:
        return [10, 0, 0], [0, 0, 10]
    
    rock_pct = total_opp[0] / total * 100
    paper_pct = total_opp[1] / total * 100
    scissors_pct = total_opp[2] / total * 100
    
    # Counter opponent's tendencies
    if rock_pct >= 40:  # Opponent plays Rock often
        # Counter with Paper
        increase = [0, 10, 0]
        decrease = [5, 0, 5]
    elif paper_pct >= 40:  # Opponent plays Paper often
        # Counter with Scissors (but also keep some Rock for bonus)
        increase = [0, 0, 10]
        decrease = [5, 5, 0]
    else:  # Opponent plays Scissors often or balanced
        # Counter with Rock (get bonus points)
        increase = [10, 0, 0]
        decrease = [0, 5, 5]
    
    # Ensure the change is valid
    if not validate(probab, increase, decrease):
        # Fallback: minimal adjustment
        return [5, 0, 5], [5, 0, 5]
    
    return increase, decrease