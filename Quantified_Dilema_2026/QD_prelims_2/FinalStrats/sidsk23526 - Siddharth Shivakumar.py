import random

# Start Paper Only First
def initial_distribution():
    return [0, 100, 0]

def re_distribute(curr, my_hist, opp_hist):
    
    # Helper to safely remove 10 points
    def get_dec(target_idx):
        d = [0, 0, 0]
        rem = 10
        
        # Try taking from target first
        take = min(curr[target_idx], rem)
        d[target_idx] = take
        rem -= take
        
        # If we need more, take from highest available
        if rem > 0:
            # Sort indices by probability (descending)
            others = sorted([i for i in range(3) if i != target_idx], 
                          key=lambda x: curr[x], reverse=True)
            for i in others:
                t = min(curr[i], rem)
                d[i] = t
                rem -= t
                if rem == 0: break
        return d

    rounds = len(opp_hist)
    inc = [0, 0, 0]

    # --- Round 3: Bot Checks ---
    # Only run this once to catch the predictable bots
    if rounds == 3:
        # Check if they played the same thing 3 times
        if opp_hist[0] == opp_hist[1] == opp_hist[2]:
            last = opp_hist[2]
            
            # Rock Bot [20,0,0] -> We want Paper (idx 1)
            if last == [20, 0, 0]:
                inc[1] = 10
                return inc, get_dec(0) # try cutting Rock
                
            # Paper Bot [0,20,0] -> We want Scissors (idx 2)
            if last == [0, 20, 0]:
                inc[2] = 10
                return inc, get_dec(1) # try cutting Paper

            # Scissor Bot [0,0,20] -> We want Rock (idx 0)
            if last == [0, 0, 20]:
                inc[0] = 10
                return inc, get_dec(2) # try cutting Scissors

    # --- Early Game: Randomize ---
    if rounds < 3:
        # Pick random slot to boost
        boost = random.randint(0, 2)
        inc[boost] = 10
        # Cut from the next one over just to be safe
        return inc, get_dec((boost + 1) % 3)

    # --- Main Strategy: Weighted Avg ---
    # Find their favorite moves
    def get_max_idx(arr): return arr.index(max(arr))
    
    last = opp_hist[-1]
    idx_1 = get_max_idx(last)
    
    # Weighted calculation
    val = float(idx_1)
    
    if rounds >= 2:
        idx_2 = get_max_idx(opp_hist[-2])
        val = 0.75 * idx_1 + 0.25 * idx_2
        
    if rounds >= 3:
        idx_3 = get_max_idx(opp_hist[-3])
        # Your custom weights
        val = 0.6 * idx_1 + 0.25 * idx_2 + 0.15 * idx_3

    pred = int(round(val))
    pred = max(0, min(2, pred)) # clamp just in case

    # 0=Rock, 1=Paper, 2=Scissors
    # If they play 'pred', we want 'beats[pred]'
    beats = {0: 1, 1: 2, 2: 0}
    loses = {0: 2, 1: 0, 2: 1}

    best_move = beats[pred]
    inc[best_move] = 10
    
    # Cut the move that loses to what we think they'll throw
    bad_move = loses[pred]
    dec = get_dec(bad_move)

    # Final sanity check for game engine
    new_p = [curr[i] + inc[i] - dec[i] for i in range(3)]
    if any(x < 0 or x > 100 for x in new_p) or sum(inc) != 10 or sum(dec) != 10:
        return [10, 0, 0], [10, 0, 0] # safe fallback

    return inc, dec