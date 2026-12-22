import numpy as np
NASH_ANCHOR = [40, 40, 20] 
HUNTING_STANCE = [50, 25, 25]

def initial_distribution():
    return [33, 33, 34]

def re_distribute(probab, data_self, data_opp):
    
    if not data_opp or not data_self:
        return [0,0,0], [0,0,0]

    my_score_est = 0
    opp_score_est = 0
    
    for i in range(len(data_opp)):
        op_move = np.argmax(data_opp[i])
        my_move = np.argmax(data_self[i])
        
        if (my_move == 0 and op_move == 2): # R beats S
            my_score_est += 2 # Bonus
        elif (my_move == 1 and op_move == 0): # P beats R
            my_score_est += 1
        elif (my_move == 2 and op_move == 1): # S beats P
            my_score_est += 1
        elif (op_move == 0 and my_move == 2): # Opp R beats My S
            opp_score_est += 2
        elif (op_move == 1 and my_move == 0): # Opp P beats My R
            opp_score_est += 1
        elif (op_move == 2 and my_move == 1): # Opp S beats My P
            opp_score_est += 1
            
    score_diff = my_score_est - opp_score_est
    
    is_looping = False
    next_loop_move = -1
    
    if len(data_opp) >= 6:
        seq = [np.argmax(d) for d in data_opp[-6:]]
        if seq[-1] == seq[-4] and seq[-2] == seq[-5] and seq[-3] == seq[-6]:
            is_looping = True
            delta = (seq[-1] - seq[-2]) % 3
            next_loop_move = (seq[-1] + delta) % 3

    is_chaser = False
    my_last_fav = np.argmax(data_self[-1])
    last_opp_counts = data_opp[-1]
    
    if len(data_opp) >= 2:
        prev_opp_counts = data_opp[-2]
        shift = np.array(last_opp_counts) - np.array(prev_opp_counts)
        if shift[(my_last_fav + 1) % 3] >= 3:
            is_chaser = True

    
    target_increase_idx = 0
    
    if score_diff > 15:
        evs = [40, 40, 20]
        diffs = np.array(evs) - np.array(probab)
        target_increase_idx = np.argmax(diffs)
 
    elif is_looping:
        target_increase_idx = (next_loop_move + 1) % 3
        
    # 3. THE TRAP (If chaser)
    elif is_chaser:
        target_increase_idx = (my_last_fav + 2) % 3
        
    # 4. THE HUNTER (Default High IQ Play)
    else:
        opp_probs = np.array(last_opp_counts) * 5.0
        
        # PREDICTION: Add inertia (momentum)
        if len(data_opp) >= 2:
            velocity = np.array(last_opp_counts) - np.array(data_opp[-2])
            opp_probs = opp_probs + (velocity * 5.0) # Project forward
        
        ev_rock = 2.0 * opp_probs[2]     # 2 pts vs S
        ev_paper = 1.0 * opp_probs[0]    # 1 pt vs R
        ev_scissors = 1.0 * opp_probs[1] # 1 pt vs P
        
        if abs(score_diff) < 10:
            ev_rock += 2.0
            
        evs = [ev_rock, ev_paper, ev_scissors]
        target_increase_idx = np.argmax(evs)

    opp_main_threat = np.argmax(last_opp_counts)
    
    target_decrease_idx = (opp_main_threat + 2) % 3
    
    # If Increase == Decrease, rotate the decrease to neutral
    if target_increase_idx == target_decrease_idx:
        target_decrease_idx = (target_increase_idx + 1) % 3

    
    increase = [0, 0, 0]
    decrease = [0, 0, 0]
    
    increase[target_increase_idx] = 10

    current_val = probab[target_decrease_idx]
    
    if current_val >= 10:
        decrease[target_decrease_idx] = 10
    else:
        decrease[target_decrease_idx] = int(current_val)
        remainder = 10 - int(current_val)
        
        neutral_idx = 3 - target_increase_idx - target_decrease_idx
        
        if probab[neutral_idx] >= remainder:
            decrease[neutral_idx] = remainder
        else:
            decrease[neutral_idx] = int(probab[neutral_idx])
            total_removed = decrease[target_decrease_idx] + decrease[neutral_idx]
            increase[target_increase_idx] = total_removed

    return increase, decrease