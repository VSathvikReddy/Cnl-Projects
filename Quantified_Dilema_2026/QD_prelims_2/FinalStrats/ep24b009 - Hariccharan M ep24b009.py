def initial_distribution():
    return {'Rock': 33 , 'Paper':33 , 'Scissor': 34}

def validate(probab,increase,decrease):
    sum=0
    for i in range(0,3):
        probab[i] = probab[i] + increase[i] - decrease[i]
        if((probab[i]<0) or (probab[i]>100)):
            return False
        sum+= probab[i]
    return sum == 100

def re_distribute(probab, data_self, data_opp):
    import numpy as np
    import random
    
    last_opp = data_opp[-1] 
    last_my = data_self[-1]
    r, p, s = last_opp

    opp_fav = max(range(3), key=lambda i: last_opp[i])
    my_fav = max(range(3), key=lambda i: last_my[i])

    beats = {0: 1, 1: 2, 2: 0}   
    beaten_by = {0: 2, 1: 0, 2: 1}

    l = len(data_self)
    Opp_Pred = 0  # Trying to predict if the opponent responds to previous actions
    for m in range(1,l):
        my = data_self[m-1]
        o1 = data_opp[m-1]
        o2 = data_opp[m]
        mfav = max(range(3), key=lambda i: my[i])
        if o2[beats[mfav]] > o1[beats[mfav]] and o2[beaten_by[mfav]] < o1[beaten_by[mfav]] :
            Opp_Pred += 1


    increase = [0, 0, 0] 
    decrease = [0, 0, 0]

    if random.random() < 0.1: # Added randomness
        increase = [10,0,0]
        decrease = [0,5,5]

    else:

        if Opp_Pred >= 0.5*l : # Trying to predict the action of Opponent and counteract
            increase[beaten_by[my_fav]] += 5
            decrease[my_fav] += 5
            increase[beats[opp_fav]] += 5
            decrease[beaten_by[opp_fav]] += 5
        else :
            increase[beats[opp_fav]] = 10
            decrease[beaten_by[opp_fav]] = 10

    if(not validate(probab,increase,decrease)):
        return [10,0,0],[10,0,0]
    
    return increase,decrease
    