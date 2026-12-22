history = {
    "my_history": [],
    "opp_history": [],
    "scores": [0, 0, 0],
    "count": 0
}

def initial_distribution():
    # Reset globals for the new pairing
    global history
    history = {
        "my_history": [],
        "opp_history": [],
        "scores": [0, 0, 0],
        "count": 0
    }
    # Asymmetric start
    return [25, 50, 25]

def get_dist(data):
    if not data: return [33, 33, 34]
    last = data[-1]
    total = sum(last)
    if total == 0: return [33, 33, 34]
    return [x / total * 100 for x in last]

def get_ev(my_idx, opp_p):
    # opp_p is [R, P, S] prob
    r, p, s = opp_p[0]/100.0, opp_p[1]/100.0, opp_p[2]/100.0
    
    if my_idx == 0: # Rock: Win(+2), Lose(-1), Tie(0)
        return (s * 2.0) - p
    elif my_idx == 1: # Paper: Win(+1), Lose(-1), Tie(0)
        return r - s
    elif my_idx == 2: # Scissor: Win(+1), Lose(-2), Tie(0)
        return p - (r * 2.0)
    return 0

def re_distribute(probab, data_self, data_opp):
    global history
    
    # First turn, dummy move
    if not data_opp:
        return [10, 0, 0], [10, 0, 0]

    last_opp = get_dist(data_opp)
    
    # Update model scores if we have history
    if history["count"] > 0:
        prev_opp_dist = history["opp_history"][-1]
        prev_my_move = history["my_history"][-1]
        
        # 1. Static: They do what they did before
        pred_static = prev_opp_dist[:]
        
        # 2. Reactive: They counter my last max
        pred_reactive = prev_opp_dist[:]
        my_fav = prev_my_move.index(max(prev_my_move))
        # 0->1, 1->2, 2->0
        beats = {0: 1, 1: 2, 2: 0}
        beaten = {0: 2, 1: 0, 2: 1}
        
        pred_reactive[beats[my_fav]] = min(100, pred_reactive[beats[my_fav]] + 10)
        pred_reactive[beaten[my_fav]] = max(0, pred_reactive[beaten[my_fav]] - 10)
        # normalize
        tot = sum(pred_reactive)
        if tot > 0: pred_reactive = [x/tot*100 for x in pred_reactive]
            
        # 3. Random
        pred_random = [33.3, 33.3, 33.3]
        
        # Calc error and update scores
        # Lower error is better, so add (200 - error)
        # Decay factor 0.9
        for i, pred in enumerate([pred_static, pred_reactive, pred_random]):
            err = sum(abs(p - a) for p, a in zip(pred, last_opp))
            history["scores"][i] = history["scores"][i] * 0.9 + (200 - err)

    # Save current state
    history["opp_history"].append(last_opp)
    history["my_history"].append(probab)
    history["count"] += 1
    
    # Pick best model
    best_idx = history["scores"].index(max(history["scores"]))
    models = ["static", "reactive", "random"]
    chosen = models[best_idx]
    
    # Generate prediction for NEXT turn
    pred_static = last_opp[:]
    
    pred_reactive = last_opp[:]
    my_curr_fav = probab.index(max(probab))
    beats = {0: 1, 1: 2, 2: 0}
    beaten = {0: 2, 1: 0, 2: 1}
    pred_reactive[beats[my_curr_fav]] = min(100, pred_reactive[beats[my_curr_fav]] + 10)
    pred_reactive[beaten[my_curr_fav]] = max(0, pred_reactive[beaten[my_curr_fav]] - 10)
    tot = sum(pred_reactive)
    if tot > 0: pred_reactive = [x/tot*100 for x in pred_reactive]

    final_pred = [33.3, 33.3, 33.3]
    if chosen == "static": final_pred = pred_static
    elif chosen == "reactive": final_pred = pred_reactive
    
    # Calculate best EV against prediction
    evs = [get_ev(i, final_pred) for i in range(3)]
    best_ev = max(evs)
    
    target = [0, 0, 0]
    if evs[0] == best_ev: target = [100, 0, 0]
    elif evs[1] == best_ev: target = [0, 100, 0]
    else: target = [0, 0, 100]
    
    # Heuristic: If random/confused, lean Rock (+2 bonus)
    if chosen == "random":
        target = [70, 0, 30]

    # Calculate moves (max 10 change)
    diff = [t - p for t, p in zip(target, probab)]
    increase = [0, 0, 0]
    decrease = [0, 0, 0]
    
    inc_budget, dec_budget = 10, 10
    
    # Handle increases
    pos_idxs = sorted([i for i in range(3) if diff[i] > 0], key=lambda i: diff[i], reverse=True)
    for i in pos_idxs:
        amt = min(inc_budget, int(diff[i]))
        increase[i] = amt
        inc_budget -= amt
        
    # Handle decreases
    neg_idxs = sorted([i for i in range(3) if diff[i] < 0], key=lambda i: diff[i])
    for i in neg_idxs:
        amt = min(dec_budget, int(abs(diff[i])))
        decrease[i] = amt
        dec_budget -= amt
        
    # Burn unused budget evenly to keep valid sum
    while inc_budget > 0:
        for i in range(3):
            if inc_budget > 0 and increase[i] < 10 and decrease[i] < 10:
                increase[i] += 1
                decrease[i] += 1
                inc_budget -= 1

    return increase, decrease