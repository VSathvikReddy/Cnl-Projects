#Initial Distribution: We start [33, 33, 34]. This is statistically safe. The slight edge on Scissors helps if we match against a "Paper Bot" in Round 1 before we have data.
#​EV Calculation:
#​Most strategies only count wins. This strategy accounts for the Rock Bonus. If the opponent plays Scissors often, playing Rock is twice as valuable as playing Scissors against Paper.
#Constraint Handling ("Burn Logic"):
#​The README and RPS.py enforce that sum(increase) and sum(decrease) must be exactly 10.
#​If our strategy wants to stay put (e.g., we are already at [100, 0, 0] winning every match), we calculate amount_to_move = 0.
#To satisfy the simulator, we add 10 to Rock and remove 10 from Rock (inc=[10,0,0], dec=[10,0,0]). The simulator validates this as legal input, but the net probability remains unchanged.

# strategies/SmartCounter.py
import random

def initial_distribution():
    # Start with a balanced distribution to gauge the opponent.
    # Slight bias towards Scissors to hedge against the "Paper Bots" 
    # mentioned in the README.
    # Rock: 33, Paper: 33, Scissor: 34
    return [33, 33, 34]

def re_distribute(probab, data_self, data_opp):
    """
    Adapts distribution by calculating Expected Value (EV) of moves
    based on the opponent's last round.
    """
    
    # 1. Analyze Opponent's Last Move
    # data_opp contains list of [Rock, Paper, Scissor] counts.
    if not data_opp:
        return [10, 0, 0], [10, 0, 0] # No change fallback

    last_opp = data_opp[-1] 
    total_throws = sum(last_opp)
    if total_throws == 0: total_throws = 1 # Safety against div by zero

    # Calculate probability of opponent's moves
    p_opp_rock = last_opp[0] / total_throws
    p_opp_paper = last_opp[1] / total_throws
    p_opp_scissor = last_opp[2] / total_throws

    # 2. Calculate Expected Value (EV) for US
    # Scoring Rule:
    # Win = 1 pt. 
    # Win with Rock = 1 + 1 Bonus = 2 pts.
    
    # EV if we play Rock: We win 2 pts if they play Scissor
    ev_rock = 2 * p_opp_scissor
    
    # EV if we play Paper: We win 1 pt if they play Rock
    ev_paper = 1 * p_opp_rock
    
    # EV if we play Scissor: We win 1 pt if they play Paper
    ev_scissor = 1 * p_opp_paper

    evs = [ev_rock, ev_paper, ev_scissor]

    # 3. Identify Best and Worst moves
    # Sort indices based on EV (High to Low)
    priority_idxs = sorted([0, 1, 2], key=lambda i: evs[i], reverse=True)
    
    best_idx = priority_idxs[0] # Move we want to INCREASE
    worst_idx = priority_idxs[2] # Move we want to DECREASE

    # If the worst move is already 0, try decreasing the middle move instead
    if probab[worst_idx] == 0:
        worst_idx = priority_idxs[1]

    # 4. Determine Shift Amount
    # We want to move 10 points from Worst -> Best.
    # Constraints: 
    # - Cannot reduce a probability below 0.
    # - Cannot increase a probability above 100.
    
    amount_to_move = 10

    # Cap based on available source (can't take more than we have)
    if probab[worst_idx] < amount_to_move:
        amount_to_move = probab[worst_idx]
    
    # Cap based on destination space (can't go over 100)
    if (probab[best_idx] + amount_to_move) > 100:
        amount_to_move = 100 - probab[best_idx]

    # 5. Construct Increase/Decrease Arrays
    # The Simulator REQUIRES sum(increase) == 10 and sum(decrease) == 10.
    #
    
    inc = [0, 0, 0]
    dec = [0, 0, 0]

    # Apply the calculated useful shift
    inc[best_idx] += amount_to_move
    dec[worst_idx] += amount_to_move

    # 6. Burn the Remainder
    # If we only moved 4 points (due to constraints), we have 6 points left.
    # We must add 6 and remove 6 to satisfy the "Sum 10" rule.
    # We apply this + and - to the SAME index (index 0), resulting in 0 net change.
    remainder = 10 - amount_to_move
    
    inc[0] += remainder
    dec[0] += remainder

    return inc, dec
		
