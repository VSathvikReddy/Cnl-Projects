# iter9_template_mimic.py
# Behaves like Template against everyone except when opponent is detected as Template.
# If opponent is Template -> predict its next push and play the move that beats that (dominate).

def initial_distribution():
    return {'Rock': 33, 'Paper': 33, 'Scissor': 34}

def _to_list(p):
    return [p.get('Rock',0), p.get('Paper',0), p.get('Scissor',0)] if isinstance(p, dict) else list(p)

def _make_dec(cur, tot=10):
    dec=[0,0,0]; rem=tot
    idxs = sorted(range(3), key=lambda i: cur[i], reverse=True)
    for i in idxs:
        take = min(cur[i], rem)
        dec[i] = take
        rem -= take
        if rem == 0:
            break
    if rem == 0:
        return dec
    for i in range(3):
        avail = cur[i]-dec[i]
        if avail<=0: continue
        take = min(avail, rem)
        dec[i]+=take
        rem-=take
        if rem==0: break
    if rem>0:
        dec[idxs[0]] += rem
    return dec

def _valid(cur,inc,dec):
    if not (isinstance(inc,list) and isinstance(dec,list) and len(inc)==3 and len(dec)==3): return False
    if sum(inc)!=10 or sum(dec)!=10: return False
    new=[cur[i]+inc[i]-dec[i] for i in range(3)]
    return all(0<=x<=100 for x in new) and sum(new)==100

_beats = {0:1,1:2,2:0}

# detect whether opponent behaves like Template:
# Template reacts to our previous favorite by increasing the move that beats it.
# We check if opponent increased that move noticeably between last two matches.

def detect_template(data_self, data_opp, delta_thresh=0.12):
    if len(data_opp) < 2 or len(data_self) < 2:
        return False
    my_prev = data_self[-2]
    my_fav = max(range(3), key=lambda i: my_prev[i])
    target = _beats[my_fav]
    prev = data_opp[-2]; now = data_opp[-1]
    prev_tot = sum(prev); now_tot = sum(now)
    if prev_tot==0 or now_tot==0:
        return False
    prev_frac = prev[target]/prev_tot
    now_frac  = now[target]/now_tot
    return (now_frac - prev_frac) >= delta_thresh

# main: follow Template normally, except when opponent is Template
def re_distribute(probab, data_self, data_opp):
    cur = _to_list(probab)
    # Detect opponent Template
    if detect_template(data_self, data_opp, delta_thresh=0.10):
        # predict Template's next push and beat it
        my_prev = data_self[-1]
        my_fav = max(range(3), key=lambda i: my_prev[i])
        templ_next = _beats[my_fav]    # Template will push move that beats our last favorite
        our_move = _beats[templ_next]  # We pick move that beats Template's next
        inc = [0,0,0]; inc[our_move] = 10
        dec = _make_dec(cur,10)
        if _valid(cur,inc,dec):
            return inc, dec
        # fallback to simple Template behavior if something invalid
    # Default: Template-like responder
    if not data_opp:
        # nothing to go on; small default nudge
        inc=[10,0,0]; dec=_make_dec(cur,10)
        if _valid(cur,inc,dec): return inc,dec
        return [10,0,0],[10,0,0]
    last = data_opp[-1]
    fav = max(range(3), key=lambda i: last[i])
    inc = [0,0,0]; inc[_beats[fav]] = 10
    dec = [0,0,0]; dec[_beats[_beats[fav]]] = 10  # remove move that loses to their fav
    if _valid(cur,inc,dec):
        return inc, dec
    # final safe fallback
    dec = _make_dec(cur,10)
    inc = [10,0,0]
    return inc, dec