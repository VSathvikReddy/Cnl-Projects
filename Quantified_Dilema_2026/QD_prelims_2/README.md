# <center>Quantified Dilemma — Prelims 2 <br>**User Guide**</center>
<center>Submit to form by:</center>

<center><b>11th Dec, 24:00 </b></center>

###### [Google Form Link](https://forms.gle/KHbEJ2EGHHiG74Xu9)
---

# How the Game Works

- This is ROCK PAPER SCISSORS but with probability included.
- Let there be **N players** (one per strategy file). Then in a round robin fashion, every player will face every other player exactly once, in a **Pairing**.

- For every **Pairing** they will fight against each other for *100 rounds*:
  - In the **1^st^ round**, both the players will give an initial probability distribution(variable_name:`probab`) for rock paper and scissors.
  - Then they play **20 matches** with that distribution, where the probability of what they pick for a **match** will be the number they provide in that distribution (e.g., `[40, 30, 30]` = 40% Rock, 30% Paper, 30% Scissor).(**Must be integers**)
  - In a given **match** :
    - Win: 1 point
    - Loss: 0 points
    - Tie: 0 points
    - If you win and you played **Rock**, you get: **1 more bonus points**.
 - After **20 matches** the one with the highest points will be the winner, and they get a **coin**(tie, no reward). And points reset
 - After every **round** the data of the opponents play will be sent to the player, where they can update their probability distribution for the next round.(After 100 rounds only the coins earned in this pairing will be preserved and added to the player coin count).
 - You can at max, remove 10 weight and add 10 weight to your probability distribution, for any invalid changes, the old `probab` will be used.

Because the game heavily favours **rock**, a group of rookies who decided to participate have coded, a strategy, which always gives paper(`[0,100,0]`).
(TLDR, we'll add a random number of strats(bots) of our own(between 0 and 20% of N) which will always play paper).

---

# ✨ How to Make Your Own Strategy

Create a new file inside the **`strategies/`** folder, or modify the `Template.py`, given.

Example: `strategies/my_best_strategy.py`


Your file **must** define two functions(and as many helper functions as you want):

- ✔ **`initial_distribution():`**
- ✔ **`re_distribute(probab, data_self, data_opp)`** 

Look at template for more info about variables

**NOTE**: Basic and commonly used libraries like `NumPy` are allowed, but any ML and AI libraries will get your submission instantly revoked.
If your submission crashes, it will the simulator willl skip it and your submission will not be evaluated.(log 2 to check in detail).

---

# ▶️ How to Run the Simulation

RPS/
├── RPS. py
├── Rounds_Simulator. py
├── README. md
└── Strategies/
. . . . . . .├── Template. py
. . . . . . .├── PAPERRRRR. py
. . . . . . .└── MyBot. py

DO NOT MODIFY THE STRUCTURE

Run the simulation with, in the `RPS folder`:
```bash
python RPS.py
```
To run the simulation but see individual pairing score:
```bash
python RPS.py -log 1
```
To run the simulation and see full detail of each round with debug msgs:
```bash
python RPS.py -log 2
```
Make sure you are using, to avoid issues:
```
Python 3.10+
```
---