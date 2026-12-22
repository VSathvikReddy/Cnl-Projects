import numpy as np

def initial_distribution():
    return [45, 28, 27]

def re_distribute(probab, data_self, data_opp):
    try:
        total = sum(data_opp)
        if total == 0:
            return probab
        
        opp_rock = (data_opp[0] / total) * 100
        opp_paper = (data_opp[1] / total) * 100
        opp_scissors = (data_opp[2] / total) * 100
        
        my_wins = sum(1 for _, r in data_self if r == 2)
        my_losses = sum(1 for _, r in data_self if r == 0)
        win_rate = my_wins / max(1, my_wins + my_losses) * 100
        
        new = list(probab)
        
        if opp_paper > 75:
            new[2] += 8
            new[0] -= 5
        elif opp_rock > 75:
            new[1] += 8
            new[2] -= 5
        elif opp_scissors > 75:
            new[0] += 8
            new[1] -= 5
        elif win_rate < 35:
            what_beat_me = [0, 0, 0]
            for choice, result in data_self:
                if result == 0:
                    if choice == 0:
                        what_beat_me[1] += 1
                    elif choice == 1:
                        what_beat_me[2] += 1
                    elif choice == 2:
                        what_beat_me[0] += 1
            worst = np.argmax(what_beat_me)
            counter = (worst + 1) % 3
            new[counter] += 6
            for i in range(3):
                if i != counter:
                    new[i] -= 3
        elif win_rate > 55:
            wins_with = [0, 0, 0]
            for choice, result in data_self:
                if result == 2:
                    wins_with[choice] += 1
            best = np.argmax(wins_with)
            new[best] += 4
            for i in range(3):
                if i != best:
                    new[i] -= 2
        
        new = [max(0, int(x)) for x in new]
        new[0] += (100 - sum(new))
        
        if sum(new) != 100 or any(x < 0 for x in new):
            return probab
        
        for i in range(3):
            if abs(new[i] - probab[i]) > 10:
                return probab
        
        return new
    except:
        return probab
