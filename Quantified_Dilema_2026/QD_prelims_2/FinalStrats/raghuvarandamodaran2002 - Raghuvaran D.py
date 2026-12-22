# ================================
#  Quantified Dilemma – Smart Bot
#  Author: Raghuvaran
# ================================

# ░░ INITIAL DISTRIBUTION ░░
# Start aggressively vs Paper bots → Paper beats Rock bots, Scissor beats Paper bots.
# But safest universal opening: slightly Scissor-leaning.
def initial_distribution():
    # Rock 30 (for bonus points if safe),
    # Paper 30,
    # Scissor 40 (beats rookies' Paper)
    return [30, 30, 40]


# Helper: checks if applying update is valid
def validate(probab, inc, dec):
    new = [probab[i] + inc[i] - dec[i] for i in range(3)]
    return all(0 <= x <= 100 for x in new) and sum(new) == 100


# ░░ REDISTRIBUTION LOGIC ░░
def re_distribute(probab, data_self, data_opp):

    # Last round opponent stats: [Rock_count, Paper_count, Scissor_count]
    last = data_opp[-1]
    r, p, s = last

    # Opponent’s top move
    fav = max(range(3), key=lambda i: last[i])

    # Maps
    # 0 Rock, 1 Paper, 2 Scissor
    beats = {0: 1, 1: 2, 2: 0}       # which move beats opponent's move
    loses_to = {0: 2, 1: 0, 2: 1}    # which move loses to opponent's move

    # Target: increase the counter-move to opponent’s favorite
    inc = [0, 0, 0]
    dec = [0, 0, 0]

    inc_move = beats[fav]            # boost this move
    dec_move = loses_to[fav]         # reduce risky move

    inc[inc_move] = 10
    dec[dec_move] = 10

    # If valid → apply it
    if validate(probab, inc, dec):
        return inc, dec

    # If invalid, fallback → stable safe distribution
    return [10, 0, 0], [10, 0, 0]
