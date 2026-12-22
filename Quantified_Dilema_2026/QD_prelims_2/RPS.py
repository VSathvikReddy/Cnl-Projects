from Rounds_Simulator import RPS_Simulator
import time
import argparse

matches_for_single_coin=20
coin_rounds = 100
extra_points_for_rock = 1
folder = "FinalStrats"

if __name__=='__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "-log",
        type=int,
        choices=[0, 1, 2],
        default=0,
        help="Logging mode: 0=off, 1=basic, 2=verbose"
    )
    args = parser.parse_args()
    log = args.log
    start = time.time()
    my_game = RPS_Simulator(folder,log)
    my_game.simulate(matches_for_single_coin,coin_rounds,extra_points_for_rock)
    end = time.time()
    print(f"\033[34mExecution time: {end-start:0.3f} \033[0m")



