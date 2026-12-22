# strategies/quant_bot.py
import random

def initial_distribution():
    # Start with strong Rock focus to exploit bonus points and bait Template
    return [50, 25, 25]  # Rock, Paper, Scissors

def re_distribute(probab, data_self, data_opp):
    """
    Meta-strategy to counter Template's predictable adaptation:
    1. Template always counters your most frequent move from last round
    2. We analyze Template's last round to deduce what it thinks our favorite was
    3. We then play the move that beats Template's expected counter
    
    This creates a "counter-the-counter" strategy that exploits Template's predictability.
    """
    if not data_opp:  # First round of a pairing
        # Start by making Template think we favor Scissors
        # This baits Template into playing Rock next round
        return [0, 0, 10], [10, 0, 0]
    
    # Get Template's distribution from last round (20 matches)
    last_template = data_opp[-1]
    total = sum(last_template)
    
    if total == 0:  # No data (shouldn't happen, but safe)
        return [5, 5, 0], [0, 0, 10]
    
    # Analyze Template's last round distribution
    template_rock = last_template[0]
    template_paper = last_template[1]
    template_scissors = last_template[2]
    
    # Determine Template's most frequent move to deduce what it was countering
    # Template's move tells us what it thought our favorite was
    
    if template_scissors >= max(template_rock, template_paper):
        # Template played mostly Scissors → it thought we played Paper
        # Next round, Template expects Paper again → will play Scissors
        # We counter with Rock (beats Scissors, gets bonus!)
        increase = [10, 0, 0]  # Increase Rock
        decrease = [0, 5, 5]   # Decrease Paper & Scissors
    
    elif template_rock >= max(template_paper, template_scissors):
        # Template played mostly Rock → it thought we played Scissors
        # Next round, Template expects Scissors → will play Rock
        # We counter with Paper (beats Rock)
        increase = [0, 10, 0]  # Increase Paper
        decrease = [5, 0, 5]   # Decrease Rock & Scissors
    
    else:  # Template played mostly Paper
        # Template played mostly Paper → it thought we played Rock
        # Next round, Template expects Rock → will play Paper
        # We counter with Scissors (beats Paper)
        increase = [0, 0, 10]  # Increase Scissors
        decrease = [5, 5, 0]   # Decrease Rock & Paper
    
    # Validate the adjustment to prevent invalid distributions
    new_prob = [probab[i] + increase[i] - decrease[i] for i in range(3)]
    
    # Check bounds
    for val in new_prob:
        if val < 0 or val > 100:
            # Fallback: minimal safe adjustment
            return [10, 0, 0], [10, 0, 0]
    
    # Check sum equals 100
    if sum(new_prob) != 100:
        return [10, 0, 0], [10, 0, 0]
    
    return increase, decrease