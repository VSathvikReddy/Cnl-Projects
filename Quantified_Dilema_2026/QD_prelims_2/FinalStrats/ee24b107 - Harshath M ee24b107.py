# final strategy submitted for the contest

# Sum of Probabs, but be 100
def initial_distribution():
    # Example: equal probability
    
    #OR you can return a list as well [33,33,34]
    # 0 = Rock
    # 1 = Paper
    # 2 = Scissor
    # Convention
    return {'Rock': 40, 'Paper': 30, 'Scissor': 30}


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
    # -----------------------------------------------------
    # Example strategy:
    #   - Increase chance of the move that beats opponent’s most frequent throw
    #   - Decrease the losing move
    # -----------------------------------------------------

    # Count opponent recent throws (last round)
    last_opp = data_opp[-1]  # e.g., [rocks, papers, scissors]
    r, p, s = last_opp

    # Find opponent's favorite
    opp_fav = max(range(3), key=lambda i: last_opp[i])

    # What beats that?
    # 0:Rock, 1:Paper, 2:Scissor
    beats = {0: 1, 1: 2, 2: 0}   # Paper beats Rock, etc.
    beaten_by = {0: 2, 1: 0, 2: 1}

    increase = [0, 0, 0] #Can give lists or dicts
    decrease = [0, 0, 0]

    # Add 10 points to the move that beats opponent's favorite
    increase[beats[opp_fav]] = 10

    # Remove 10 points from the move that loses to their favorite
    decrease[beaten_by[opp_fav]] = 10

    #If that can't be done, do nothing 10-10 = 0
    if(not validate(probab,increase,decrease)):
        return [10,0,0],[10,0,0]
    
    return increase,decrease
    