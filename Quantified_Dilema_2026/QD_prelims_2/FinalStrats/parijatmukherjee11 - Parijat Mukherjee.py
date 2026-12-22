# rightertheoriginal.py

# Sum of Probabs, but be 100
def initial_distribution():
    # Example: equal probability
    
    #OR you can return a list as well [33,33,34]
    # 0 = Rock
    # 1 = Paper
    # 2 = Scissor
    # Convention
    return {'Rock': 34, 'Paper': 33, 'Scissor': 33}


#Helper function defined by me.
def generate_prob(data_opp):
    data = data_opp[len(data_opp) - 5:]
    count = [0, 0, 0]
    for row in data:
        for i in range(3):
            count[i] += row[i]
            if i == 2:
                count[i] += row[i]
    s = sum(count)
    for i in range(3):
        count[i] = int(count[i] / s * 100)
    count = [count[2], count[0], count[1]]
    if sum(count) < 100:
        count[0] += 100 - sum(count)
    if sum(count) > 100:
        count[2] -= sum(count) - 100
    return count


def triples_sum_to_10():
    for a in range(11):
        for b in range(11 - a):
            c = 10 - a - b
            yield (a, b, c)


def fit(old, new):
    diff = [n - o for o, n in zip(old, new)]

    best_err = float('inf')
    best_pair = None

    all_triples = list(triples_sum_to_10())

    for inc in all_triples:
        for dec in all_triples:
            # check how close inc - dec is to diff
            err = sum(abs((inc[i] - dec[i]) - diff[i]) for i in range(3))
            if err < best_err:
                best_err = err
                best_pair = (inc, dec)

    return best_pair


# A copy of these variables is passed, so you cant modify them in the main simulation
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
    target = generate_prob(data_opp)
    inc, dec = fit(probab, target)
    return (inc, dec)
    