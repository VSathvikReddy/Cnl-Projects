def initial_distribution():
    return [35, 25, 40]

def re_distribute(probab, data_self, data_opp):
    if not data_opp:
        return [10, 0, 0], [10, 0, 0]
    
    recent = min(4, len(data_opp))
    opp_totals = [0, 0, 0]
    
    for i in range(recent):
        idx = len(data_opp) - recent + i
        w = 1.0 + i * 0.5
        for j in range(3):
            opp_totals[j] += data_opp[idx][j] * w
    
    total = sum(opp_totals)
    if total == 0:
        return [10, 0, 0], [10, 0, 0]
    
    opp_pct = [opp_totals[i] / total for i in range(3)]
    beats = {0: 1, 1: 2, 2: 0}
    loses = {0: 2, 1: 0, 2: 1}
    most = max(range(3), key=lambda i: opp_totals[i])
    least = min(range(3), key=lambda i: opp_totals[i])
    
    inc = [0, 0, 0]
    dec = [0, 0, 0]
    
    if opp_pct[1] > 0.65:
        inc[2] = 10
        dec[0] = 10
    elif opp_pct[2] > 0.6:
        inc[0] = 10
        dec[1] = 10
    elif opp_pct[0] > 0.55:
        inc[1] = 10
        dec[2] = 10
    else:
        counter = beats[most]
        inc[counter] = 6
        remaining = 4
        
        if counter == 0:
            inc[2] = remaining
        elif counter == 1:
            inc[0] = remaining
        else:
            inc[0] = remaining
            
        dec[loses[counter]] = 6
        dec[least] = 4
    
    new_p = [probab[i] + inc[i] - dec[i] for i in range(3)]
    
    if not is_valid(new_p):
        inc = [0, 0, 0]
        dec = [0, 0, 0]
        inc[beats[most]] = 10
        dec[loses[beats[most]]] = 10
        new_p = [probab[i] + inc[i] - dec[i] for i in range(3)]
        if not is_valid(new_p):
            return [10, 0, 0], [10, 0, 0]
    
    return inc, dec

def is_valid(probab):
    if len(probab) != 3:
        return False
    for p in probab:
        if p < 0 or p > 100:
            return False
    return sum(probab) == 100
