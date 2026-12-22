import random

_HISTORY = {}

def initial_distribution():
    # Example: equal probability
    
    #OR you can return a list as well [33,33,34]
    # 0 = Rock
    # 1 = Paper
    # 2 = Scissor
    # Convention
    return {'Rock': 35, 'Paper': 35, 'Scissor': 30}


#Helper function defined by me.
def validate(probab,increase,decrease):
    sum=0
    for i in range(0,3):
        probab[i] = probab[i] + increase[i] - decrease[i]
        if((probab[i]<0) or (probab[i]>100)):
            return False
        sum+= probab[i]
    return sum == 100


# A copy of these variables is passes, so you cant modify them in the main simulation
# probab: current probability distribution [r, p, s]
# data_self: list of past rounds → each round is [rock_count, paper_count, scissor_count]
# data_opp: same structure for opponent
#Eg;
# data_opp = [
#     [20,0,0],  # Round 1 outcomes: 
#     [14,2,4],  # Round 2 outcomes: 
# ]
#
# RETURN:
# (increase, decrease)
# where:
#   - both are lists of 3 integers, or dictionaries
#   - sum(increase) == 10
#   - sum(decrease) == 10
def re_distribute(probab, data_self, data_opp):
    
    
    r_w = 0
    p_w = 0
    s_w = 0
    total = 0
    
    rounds_played = len(data_opp)
    
    depth = min(12, rounds_played)
    
    for i in range(depth):
        
        idx = rounds_played - 1 - i
        past_move = data_opp[idx]
        
        
        multiplier = (depth - i) * 2
        
        r_w += past_move[0] * multiplier
        p_w += past_move[1] * multiplier
        s_w += past_move[2] * multiplier
        total += (sum(past_move) * multiplier)

   
    if total == 0:
        opp_pred = [33, 33, 34] # fallback
    else:
        opp_pred = [r_w/total, p_w/total, s_w/total]

    
    
    # Value of playing Rock (wins against scissors)
    val_rock = 2.0 * opp_pred[2]
    # Value of playing Paper (wins against rock)
    val_paper = 1.0 * opp_pred[0]
    # Value of playing Scissors (wins against paper)
    val_scissor = 1.0 * opp_pred[1]
    
    current_values = [val_rock, val_paper, val_scissor]

    
    best_option = current_values.index(max(current_values))
    worst_option = current_values.index(min(current_values))
    
    
    if max(current_values) - min(current_values) < 0.08:
        ideal = [40, 40, 20]
        
        gaps = [probab[i] - ideal[i] for i in range(3)]
        
        best_option = gaps.index(min(gaps))
        worst_option = gaps.index(max(gaps))

    
    add_list = [0, 0, 0]
    remove_list = [0, 0, 0]
    
    
    add_list[best_option] = 10
    
    
    current_worst = probab[worst_option]
    
    if current_worst >= 10:
        
        remove_list[worst_option] = 10
    else:
       
        remove_list[worst_option] = current_worst
        leftover = 10 - current_worst
        
        
        for i in range(3):
            if i != best_option and i != worst_option:
                middle_idx = i
                
       
        if probab[middle_idx] >= leftover:
            remove_list[middle_idx] = leftover
        else:
            
            remove_list[middle_idx] = probab[middle_idx]
            final_scrap = leftover - probab[middle_idx]
            remove_list[best_option] = final_scrap

    return add_list, remove_list
    