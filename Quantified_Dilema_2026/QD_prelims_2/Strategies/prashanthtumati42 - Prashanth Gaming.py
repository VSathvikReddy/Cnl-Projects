import numpy as np
def initial_distribution():
    return [10, 70, 20] 
def validate(probab, inc, dec):
    new = [probab[i] + inc[i] - dec[i] for i in range(3)]
    return all(0 <= x <= 100 for x in new) and sum(new) == 100
def re_distribute(probab, data_self, data_opp):
    last_opp = data_opp[-1] 
    opp_fav_index = np.argmax(last_opp) 
    our_target_index = (opp_fav_index + 1) % 3 
    our_decrease_index = (opp_fav_index + 2) % 3 
    increase = [0, 0, 0]
    decrease = [0, 0, 0]
    increase[our_target_index] = 10
    decrease[our_decrease_index] = 10 
    if not validate(probab, increase, decrease):
        return [10, 0, 0], [10, 0, 0]      
    return increase, decrease