def initial_distribution():
    return [40, 40, 20]

def validate(probab, increase, decrease):
    valid_probab = [0, 0, 0]
    total = 0
    for i in range(3):
        valid_probab[i] = probab[i] + increase[i] - decrease[i]
        if valid_probab[i] < 0 or valid_probab[i] > 100:
            return False
        total += valid_probab[i]
    return total == 100

def re_distribute(probab, data_self, data_opp):
    recent = data_opp[-1:]
    
    total_r, total_p, total_s = 0, 0, 0
    
    for r, p, s in recent:
        total_r += r
        total_p += p
        total_s += s
        
    total_moves = total_r + total_p + total_s
    if total_moves == 0:
        return [0,0,0], [0,0,0]

    opp_prob_r = total_r / total_moves
    opp_prob_p = total_p / total_moves
    opp_prob_s = total_s / total_moves
    
    ev_rock = 2 * opp_prob_s
    ev_paper = 1 * opp_prob_r
    ev_scissor = 1 * opp_prob_p
    
    evs = [ev_rock, ev_paper, ev_scissor]
    best_move_idx = evs.index(max(evs))
    
    increase = [0, 0, 0]
    decrease = [0, 0, 0]
    
    indices = sorted(range(3), key=lambda k: evs[k])
    worst_idx = indices[0]
    middle_idx = indices[1]
    best_idx = indices[2]

    needed = 10
    
    available = probab[worst_idx]
    take = min(needed, available)
    decrease[worst_idx] += take
    needed -= take
    
    if needed > 0:
        available = probab[middle_idx]
        take = min(needed, available)
        decrease[middle_idx] += take
        needed -= take
    
    increase[best_idx] = 10 - needed 
    
    if not validate(probab, increase, decrease):
        return [0,0,0], [0,0,0]
        
    return increase, decrease
