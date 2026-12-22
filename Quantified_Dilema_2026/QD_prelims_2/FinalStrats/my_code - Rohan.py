import random
import numpy as np
from collections import defaultdict

class StrategyState:
    def __init__(self):
        self.opponent_history = []
        self.self_history = []
        self.move_counts = defaultdict(lambda: [0, 0, 0])
        self.opponent_models = {}
        
    def update(self, opponent_name, self_data, opp_data):
        if opponent_name not in self.opponent_models:
            self.opponent_models[opponent_name] = OpponentModel()
        
        if opp_data:
            self.opponent_models[opponent_name].update(opp_data[-1])
            last_opp = opp_data[-1]
            for i in range(3):
                self.move_counts[opponent_name][i] += last_opp[i]
        
        self.self_history = self_data
        self.opponent_history = opp_data

state = StrategyState()
current_opponent = "unknown"

class OpponentModel:
    def __init__(self):
        self.history = []
        self.transition_counts = np.zeros((3, 3))
        self.last_move = None
        
    def update(self, round_data):
        r, p, s = round_data
        total = r + p + s
        
        if total > 0:
            probs = [r/total, p/total, s/total]
            current_move = np.argmax(probs)
            
            if self.last_move is not None:
                self.transition_counts[self.last_move][current_move] += 1
            
            self.last_move = current_move
            self.history.append(probs)
    
    def predict(self):
        if not self.history:
            return [0.33, 0.33, 0.34]
        
        if self.last_move is not None and len(self.history) > 3:
            row = self.transition_counts[self.last_move]
            total = row.sum()
            if total > 0:
                markov_pred = row / total
                recent = np.array(self.history[-3:]).mean(axis=0)
                return (markov_pred * 0.6 + recent * 0.4).tolist()
        
        recent = np.array(self.history[-min(3, len(self.history)):]).mean(axis=0)
        return recent.tolist()
    
    def is_paper_bot(self):
        if len(self.history) < 3:
            return False
        
        recent = self.history[-5:] if len(self.history) >= 5 else self.history
        paper_consistent = all(h[1] > 0.9 for h in recent)
        
        if len(self.history) >= 5:
            paper_avg = sum(h[1] for h in self.history[-5:]) / 5
            return paper_consistent and paper_avg > 0.95
        
        return paper_consistent

def initial_distribution():
    return [25, 50, 25]

def re_distribute(probab, data_self, data_opp):
    global current_opponent, state
    opponent_name = identify_opponent(data_opp)
    current_opponent = opponent_name
    state.update(opponent_name, data_self, data_opp)

    if opponent_name in state.opponent_models:
        model = state.opponent_models[opponent_name]
    else:
        model = OpponentModel()
        state.opponent_models[opponent_name] = model
    
    if model.is_paper_bot():
        target = [20, 0, 80]
        return make_adjustment(probab, target, "aggressive")
    
    opponent_pred = model.predict()
    opp_r, opp_p, opp_s = opponent_pred
    
    ev_rock = opp_s * 2 - opp_p
    ev_paper = opp_r * 1 - opp_s
    ev_scissors = opp_p * 1 - opp_r
    
    unpredictability_bonus = 0
    if len(data_self) > 20:
        self_totals = [0, 0, 0]
        for rd in data_self[-10:]:
            for i in range(3):
                self_totals[i] += rd[i]
        total_moves = sum(self_totals)
        if total_moves > 0:
            self_freq = [t/total_moves for t in self_totals]
            ev_rock += 0.2 * (1 - self_freq[0])
            ev_paper += 0.2 * (1 - self_freq[1])
            ev_scissors += 0.2 * (1 - self_freq[2])
    
    evs = [ev_rock, ev_paper, ev_scissors]
    temperature = 0.25
    exp_evs = [np.exp(ev/temperature) for ev in evs]
    total_exp = sum(exp_evs)
    target = [int(100 * e/total_exp) for e in exp_evs]
    
    for i in range(3):
        if target[i] < 8:
            max_idx = target.index(max(target))
            transfer = 8 - target[i]
            if target[max_idx] > transfer + 8:
                target[max_idx] -= transfer
                target[i] = 8
    
    total = sum(target)
    if total != 100:
        diff = 100 - total
        max_ev_idx = evs.index(max(evs))
        target[max_ev_idx] += diff
    
    if random.random() < 0.12 and len(data_self) > 8:
        optimal_idx = target.index(max(target))
        loses_to_optimal = {0: 2, 1: 0, 2: 1}
        bluff_idx = loses_to_optimal[optimal_idx]
        deceptive_target = [20, 20, 20]
        deceptive_target[bluff_idx] = 60
        total = sum(deceptive_target)
        if total != 100:
            deceptive_target = [int(100*d/total) for d in deceptive_target]
        return make_adjustment(probab, deceptive_target, "moderate")
    return make_adjustment(probab, target, "balanced")

def identify_opponent(data_opp):
    if not data_opp:
        return "unknown"
    
    if len(data_opp) >= 3:
        recent_paper = all(rd[1] > 18 for rd in data_opp[-3:])
        if recent_paper:
            return "paper_bot"
    
    if len(data_opp) >= 3:
        recent_rock = sum(rd[0] for rd in data_opp[-3:])
        recent_total = sum(sum(rd) for rd in data_opp[-3:])
        if recent_total > 0 and recent_rock/recent_total > 0.6:
            return "rock_heavy"
    
    if len(data_opp) >= 5:
        variances = []
        for i in range(3):
            values = [rd[i] for rd in data_opp[-5:]]
            mean = sum(values) / 5
            variance = sum((v - mean) ** 2 for v in values) / 5
            variances.append(variance)
        if all(v > 20 for v in variances):
            return "random"
    
    return "adaptive"

def make_adjustment(current, target, mode="balanced"):
    mode_settings = {
        "aggressive": 0.9,
        "balanced": 0.7,
        "moderate": 0.5, 
        "cautious": 0.3 
    }
    aggression = mode_settings.get(mode, 0.7)
    increase = [0, 0, 0]
    decrease = [0, 0, 0]
    for i in range(3):
        diff = target[i] - current[i]
        if diff > 0:
            increase[i] = min(10, int(diff * aggression))
        elif diff < 0:
            decrease[i] = min(10, int(-diff * aggression))
    fill_adjustment(increase, decrease, current, target)
    new_prob = [current[i] + increase[i] - decrease[i] for i in range(3)]
    if (all(0 <= x <= 100 for x in new_prob) and 
        sum(new_prob) == 100 and
        sum(increase) == 10 and 
        sum(decrease) == 10):
        return increase, decrease
    return safe_fallback(current)

def fill_adjustment(inc, dec, current, target):
    total_inc = sum(inc)
    if total_inc < 10:
        remaining = 10 - total_inc
        needs = [(target[i] - current[i] - inc[i], i) 
                for i in range(3) if target[i] > current[i] + inc[i]]
        needs.sort(reverse=True)
        
        for need, idx in needs:
            if remaining <= 0:
                break
            add = min(remaining, need)
            inc[idx] += add
            remaining -= add

        while remaining > 0:
            idx = random.randint(0, 2)
            inc[idx] += 1
            remaining -= 1
    
    total_dec = sum(dec)
    if total_dec < 10:
        remaining = 10 - total_dec
        needs = [(current[i] - dec[i] - target[i], i) 
                for i in range(3) if current[i] - dec[i] > target[i]]
        needs.sort(reverse=True)
        
        for need, idx in needs:
            if remaining <= 0:
                break
            sub = min(remaining, need)
            dec[idx] += sub
            remaining -= sub
        
        while remaining > 0:
            candidates = [(current[i] - dec[i], i) for i in range(3) if current[i] - dec[i] > 0]
            if candidates:
                candidates.sort(reverse=True)
                _, idx = candidates[0]
                dec[idx] += 1
                remaining -= 1
            else:
                break

def safe_fallback(current):
    min_idx = current.index(min(current))
    
    if current[min_idx] < 10:
        candidates = [(current[i], i) for i in range(3) if i != min_idx]
        candidates.sort()
        min_idx = candidates[0][1]
    
    increase = [10, 0, 0]
    decrease = [0, 0, 0]
    decrease[min_idx] = 10
    
    new_prob = [current[i] + increase[i] - decrease[i] for i in range(3)]
    if all(0 <= x <= 100 for x in new_prob) and sum(new_prob) == 100:
        return increase, decrease
    return [10, 0, 0], [10, 0, 0]