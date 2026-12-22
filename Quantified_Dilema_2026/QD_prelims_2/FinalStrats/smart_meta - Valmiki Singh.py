STRATEGY_NAME = "Smart_Meta_Breaker"

def initial_distribution():
    # Start balanced. We don't know if the opponent is a "Paper Bot"
    # or a "Rock Spammer" yet.
    # [Rock, Paper, Scissor]
    return [34, 33, 33]

def validate_move(probab, inc, dec):
    """Helper to ensure we don't return invalid probabilities"""
    new_prob = [probab[i] + inc[i] - dec[i] for i in range(3)]
    # Check if any value goes below 0 or above 100
    if any(x < 0 or x > 100 for x in new_prob):
        return False
    # Check if sums are correct (Simulator requires exactly 10 change)
    if sum(inc) != 10 or sum(dec) != 10:
        return False
    return True

def re_distribute(probab, data_self, data_opp):
    """
    Logic:
    1. Calculate Expected Value (EV) of playing R, P, or S based on 
       what the opponent played last round.
    2. Identify the BEST move (Highest EV).
    3. Identify WORST moves (Lowest EV) to drain probability from.
    4. Move 10 points from Worst -> Best.
    """
    
    # 1. Get opponent's counts from the last 20 matches
    # data_opp is a list of lists. We want the last one.
    # Format: [Rock_Count, Paper_Count, Scissor_Count]
    last_opp = data_opp[-1]
    
    r_opp = last_opp[0]
    p_opp = last_opp[1]
    s_opp = last_opp[2]

    # 2. Calculate Expected Value (EV)
    # Win with Rock = 2 pts (1 win + 1 bonus)
    # Win with Paper = 1 pt
    # Win with Scissor = 1 pt
    
    # EV = (Points for winning) * (Probability opponent loses to this)
    
    # If I play Rock, I beat Scissors. Value = 2 * (Opponent Scissor Count)
    ev_rock = 2 * s_opp 
    
    # If I play Paper, I beat Rock. Value = 1 * (Opponent Rock Count)
    ev_paper = 1 * r_opp
    
    # If I play Scissor, I beat Paper. Value = 1 * (Opponent Paper Count)
    ev_scissor = 1 * p_opp

    ev_scores = [ev_rock, ev_paper, ev_scissor]

    # 3. Find Best and Worst Indices
    # best_idx is where we want to ADD probability
    best_idx = ev_scores.index(max(ev_scores))
    
    # We sort indices by EV (Low to High) to find where to CUT probability
    # We prefer cutting the move with the LOWEST EV.
    sorted_indices = sorted(range(3), key=lambda i: ev_scores[i])
    
    # 4. Construct Increase and Decrease Arrays
    increase = [0, 0, 0]
    decrease = [0, 0, 0]
    
    # We always put all 10 increase points into the BEST move
    increase[best_idx] = 10
    
    # We need to find 10 points to remove.
    # We try to remove from the WORST move first.
    # If the worst move doesn't have 10 points, we take what we can 
    # and move to the SECOND worst.
    
    points_needed_to_cut = 10
    
    for idx in sorted_indices:
        if idx == best_idx: 
            continue # Don't cut from the move we are boosting
            
        current_val = probab[idx]
        
        if current_val >= points_needed_to_cut:
            # We can take all we need from this bad move
            decrease[idx] += points_needed_to_cut
            points_needed_to_cut = 0
            break
        else:
            # Take everything this move has, and continue to the next
            decrease[idx] += current_val
            points_needed_to_cut -= current_val
            
    # Fail-safe: If we still need to cut (e.g., best_idx had 100 prob), 
    # we might be stuck. But the logic above usually handles it.
    # If math fails (sum != 10), return a "do nothing" (safe mode)
    if points_needed_to_cut > 0:
        # This implies we couldn't find 10 points to cut from non-best moves.
        # This usually only happens if we are already at 100% on the best move.
        # In that case, we can just return dummy values that cancel out 
        # (e.g. +10/-10 on the same index) or just [10,0,0], [10,0,0]
        return [10, 0, 0], [10, 0, 0]

    return increase, decrease