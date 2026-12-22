#da25b043.py
# Rock-Paper-Scissors with chaos disruption mechanics
# Similar to your attendance ChaosAttacker but adapted for RPS

def initial_distribution():
    """
    Start balanced. Will shift to counter opponent + chaos disruption.
    """
    return {'Rock': 33, 'Paper': 33, 'Scissor': 34}


def validate(probab, increase, decrease):
    """Validate probability distribution changes"""
    sum_prob = 0
    for i in range(0, 3):
        probab[i] = probab[i] + increase[i] - decrease[i]
        if (probab[i] < 0) or (probab[i] > 100):
            return False
        sum_prob += probab[i]
    return sum_prob == 100


def re_distribute(probab, data_self, data_opp):
    """
    Chaos Attacker strategy for RPS:
    
    1. Normal mode: Counter opponent's last round (like template)
    2. Chaos mode: Play unexpected move to disrupt patterns
    3. Trigger chaos when opponent is predictable (stable strategy)
    4. Keep chaos for several rounds to force errors
    
    Similar to your attendance chaos but for RPS:
    - Detect stable opponent pattern
    - Trigger chaos burst
    - Play counter to counter (disrupt their adaptation)
    - Revert to normal mode after chaos
    """
    
    import random
    
    increase = [0, 0, 0]
    decrease = [0, 0, 0]
    
    # Define lookup tables
    beats = {0: 1, 1: 2, 2: 0}   # What beats each move
    loses_to = {0: 2, 1: 0, 2: 1}  # What loses to each move
    
    # ═══════════════════════════════════════════════════════════════════════
    # ROUND 1: No data yet
    # ═══════════════════════════════════════════════════════════════════════
    
    if len(data_opp) == 0:
        return increase, decrease
    
    # Get LAST round data
    last_opp = data_opp[-1]
    opp_moves = [last_opp[0], last_opp[1], last_opp[2]]
    opp_fav = opp_moves.index(max(opp_moves))
    
    counter_move = beats[opp_fav]
    
    # ═══════════════════════════════════════════════════════════════════════
    # CHAOS DETECTION (Round 50+): Is opponent's strategy very stable?
    # ═══════════════════════════════════════════════════════════════════════
    
    chaos_trigger = False
    stability_score = 0
    
    if len(data_opp) >= 6:
        # Check last 50 rounds for pattern stability
        recent_history = data_opp[-6:]
        
        # Count how many rounds had same favorite move
        favorite_counts = {0: 0, 1: 0, 2: 0}
        for round_data in recent_history:
            fav = round_data.index(max(round_data))
            favorite_counts[fav] += 1
        
        # Stability = how dominant is the most common move
        max_count = max(favorite_counts.values())
        stability_score = max_count / 6  # 0.0 to 1.0
        
        # Trigger chaos if opponent is VERY predictable (80%+ same move)
        if stability_score > 0.8:
            chaos_trigger = True
    
    # ═══════════════════════════════════════════════════════════════════════
    # STRATEGY DECISION
    # ═══════════════════════════════════════════════════════════════════════
    
    if chaos_trigger:
        # CHAOS MODE: Play unpredictable move
        # They expect counter_move, so play counter-counter (beats_backwards)
        beats_backwards = {0: 2, 1: 0, 2: 1}
        chaos_move = beats_backwards[counter_move]  # Play what beats their counter
        
        increase[chaos_move] = 10
        decrease[(chaos_move - 1) % 3] = 10
    else:
        # NORMAL MODE: Counter opponent's favorite move
        increase[counter_move] = 10
        decrease[loses_to[opp_fav]] = 10
    
    # ═══════════════════════════════════════════════════════════════════════
    # VALIDATION
    # ═══════════════════════════════════════════════════════════════════════
    
    probab_copy = probab.copy() if isinstance(probab, dict) else probab[:]
    if validate(probab_copy, increase, decrease):
        return increase, decrease
    
    # Fallback: Simple counter
    increase = [0, 0, 0]
    decrease = [0, 0, 0]
    
    increase[counter_move] = 10
    decrease[loses_to[opp_fav]] = 10
    
    if validate(probab.copy() if isinstance(probab, dict) else probab[:], increase, decrease):
        return increase, decrease
    
    # Last resort: no changes
    return [0, 0, 0], [0, 0, 0]