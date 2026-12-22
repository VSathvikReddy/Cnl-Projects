def initial_distribution():
    return {'Rock': 30, 'Paper': 40, 'Scissor': 30}

def re_distribute(probab, data_self, data_opp):
    import random
    if not data_opp:
        inc = [0,0,0]
        dec = [0,0,0]
        i = random.randrange(3)
        j = (i+1) % 3
        inc[i] = 10
        dec[j] = 10
        return inc, dec
    last = data_opp[-1]
    opp_fav = max(range(3), key=lambda i: last[i])
    beats = {0:1,1:2,2:0}
    target = beats[opp_fav]
    others = [i for i in range(3) if i != target]
    dec = [0,0,0]
    remain = 10
    for i in sorted(others, key=lambda x: probab[x], reverse=True):
        take = min(probab[i], remain)
        dec[i] = int(take)
        remain -= dec[i]
        if remain == 0:
            break
    if remain > 0:
        for i in sorted(range(3), key=lambda x: probab[x], reverse=True):
            if i in others:
                continue
            take = min(probab[i], remain)
            dec[i] = int(take)
            remain -= dec[i]
            if remain == 0:
                break
    inc = [0,0,0]
    if sum(dec) == 10:
        inc[target] = 10
        return inc, dec
    remain = 10
    cap = [max(0, 100 - (probab[i] - dec[i])) for i in range(3)]
    for i in sorted(range(3), key=lambda x: cap[x], reverse=True):
        put = min(cap[i], remain)
        inc[i] = int(put)
        remain -= inc[i]
        if remain == 0:
            break
    if remain > 0:
        for i in range(3):
            if cap[i] > inc[i]:
                add = min(cap[i] - inc[i], remain)
                inc[i] += int(add)
                remain -= int(add)
                if remain == 0:
                    break
    if sum(inc) != 10 or sum(dec) != 10:
        return [10,0,0], [10,0,0]
    return inc, dec
