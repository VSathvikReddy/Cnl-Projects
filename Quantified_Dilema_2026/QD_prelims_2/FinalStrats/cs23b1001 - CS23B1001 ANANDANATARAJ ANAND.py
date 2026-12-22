
def initial_distribution():
    return [60, 20, 20]


def safe(p):
    p = [max(0, int(x)) for x in p]
    s = sum(p)
    if s == 0:
        return [33, 33, 34]
    p = [int(x * 100 / s) for x in p]
    diff = 100 - sum(p)
    p[0] += diff
    return p


def make_inc_dec(old, target):

    diff = [target[i] - old[i] for i in range(3)]
    raw_inc = [max(0, x) for x in diff]
    raw_dec = [max(0, -x) for x in diff]

    sum_inc = sum(raw_inc)
    sum_dec = sum(raw_dec)
    if sum_inc == 0 and sum_dec == 0:
        return [0, 0, 0], [0, 0, 0]
    if sum_inc == 0:
        inc = [0, 0, 0]
    else:
        inc = [int(x * 10 / sum_inc) for x in raw_inc]

    if sum_dec == 0:
        dec = [0, 0, 0]
    else:
        dec = [int(x * 10 / sum_dec) for x in raw_dec]
    inc[0] += 10 - sum(inc)
    dec[0] += 10 - sum(dec)

    return inc, dec


def re_distribute(probab, data_self, data_opp):
    if not data_opp:
        return [0, 0, 0], [0, 0, 0]

    R = data_opp.count(0)
    P = data_opp.count(1)
    S = data_opp.count(2)
    if P > R and P > S:
        target = [10, 10, 80] 
    elif R > P and R > S:
        target = [10, 80, 10]  
    else:
        target = [80, 10, 10] 

    old = safe(probab)
    target = safe(target)

    inc, dec = make_inc_dec(old, target)
    return inc, dec
