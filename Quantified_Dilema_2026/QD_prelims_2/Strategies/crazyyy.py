import random

def initial_distribution():
    # Random valid distribution that sums to 100
    a = random.randint(0, 100)
    b = random.randint(0, 100 - a)
    c = 100 - (a + b)
    return [a, b, c]

def validate(probab, inc, dec):
    new = [probab[i] + inc[i] - dec[i] for i in range(3)]
    return all(0 <= x <= 100 for x in new) and sum(new) == 100

def re_distribute(probab, data_self, data_opp):
    # Randomly choose how to distribute 10 increase points
    inc = [0, 0, 0]
    dec = [0, 0, 0]

    # Randomly generate an increase list that sums to 10
    inc_r = random.randint(0, 10)
    inc_p = random.randint(0, 10 - inc_r)
    inc_s = 10 - (inc_r + inc_p)
    inc = [inc_r, inc_p, inc_s]

    # Randomly generate a decrease list that sums to 10
    dec_r = random.randint(0, 10)
    dec_p = random.randint(0, 10 - dec_r)
    dec_s = 10 - (dec_r + dec_p)
    dec = [dec_r, dec_p, dec_s]

    # If invalid, return a safe fallback move:
    # increase = [10,0,0], decrease = [10,0,0] (net zero effect)
    if not validate(probab, inc, dec):
        return [10, 0, 0], [10, 0, 0]

    return inc, dec
