import importlib
import os
import threading
import copy
from random import randint

RED = "\033[31m"
YELLOW = "\033[33m"
RESET = "\033[0m"

def run_with_timeout(func, timeout=1):
    result = [None]
    err = [None]

    def wrapper():
        try:
            result[0] = func()
        except Exception as e:
            err[0] = e

    t = threading.Thread(target=wrapper)
    t.start()
    t.join(timeout)

    if t.is_alive():
        return None, TimeoutError("Function timed out")
    if err[0] is not None:
        return None, err[0]
    return result[0], None

def kill_all_threads():
    current = threading.current_thread()
    for t in threading.enumerate():
        if t is current:
            continue
        if not t.is_alive():
            continue
        
        try:
            if hasattr(t, "stop"):
                t.stop()
        except:
            pass

class RPS_Simulator:
    rps_map = {"Rock":0,"Paper":1,"Scissor":2}

    def __init__(self,strategy_folder,log):
        self.load_strategy(strategy_folder)
        self.log = log

    def print1(self, *items, color=None):
        if self.log >= 1:
            if color:
                print(color, end="")
            print(*items)
            if color:
                print(RESET, end="")

    def load_strategy(self,strategy_folder):
        self.strats = {}
        self.points = {}
        self.competitors = []
        for file in os.listdir(strategy_folder):
            if file.endswith('.py'):

                module_name = file[:-3]
                module_path = f"{strategy_folder}.{module_name}"
                module = importlib.import_module(module_path)
                print

                self.competitors.append(module_name)
                self.strats[module_name] = module
                self.points[module_name] = 0

    def simulate(self,internal_rounds,coin_rounds,extra_points):
        self.internal_rounds = internal_rounds
        self.coin_rounds = coin_rounds
        self.extra = extra_points
        n = len(self.strats)

        for i in range(0,n):
            for j in range(i+1,n):
                self.print1(f"{self.competitors[i]} vs {self.competitors[j]}:")
                self.start_fight(self.competitors[i],self.competitors[j])
        self.print1("-------------------------------------------------")

        sorted_points = dict(sorted(self.points.items(), key=lambda item: item[1]))
        for competitors,respective_points in sorted_points.items():

            print(f"{competitors}:{YELLOW}{respective_points} coins{RESET}")

        kill_all_threads()

        

    def validate(self, probab, exp_sum):
        if not isinstance(probab, list) or len(probab) != 3:
            return False
        for x in probab:
            if ((not isinstance(x, int)) or (x < 0 ) or (x > exp_sum)):
                return False
        return sum(probab) == exp_sum
    
    def update(self,probab,increase,decrease):
        if not (self.validate(increase,10) and self.validate(decrease,10)):
            if(self.log>=2):
                print(f"{RED}Error in update values{RESET}")
            return probab
        new_probab = [
            probab[i] + increase[i] - decrease[i]
            for i in range(3)
        ]
        if not self.validate(new_probab,100):
            if(self.log>=2):
                print(f"{RED}Invalid probab post update{RESET}")
            return probab
        return new_probab


    def call_to_module(self,module_name,probab,data_self,data_opp):
        data_self_copy = [row[:] for row in data_self]
        data_opp_copy = [row[:] for row in data_opp]
        return self.strats[module_name].re_distribute(
            probab[:],
            data_self_copy,
            data_opp_copy
        )

    def standard(self,container):
        if(isinstance(container, list)):
            return container
        elif(isinstance(container, dict)):
            ls = [0,0,0]
            ls[0]=container["Rock"]
            ls[1]=container["Paper"]
            ls[2]=container["Scissor"]
            return ls
        else:
            return [0,0,0]
    
    def start_fight(self,module1_name,module2_name):
        dist1, err1 = run_with_timeout(self.strats[module1_name].initial_distribution)
        dist2, err2 = run_with_timeout(self.strats[module2_name].initial_distribution)
        if err1:
            self.print1(f"{module1_name} is crashing:", err1,color=RED)
            self.print1()
            return
        if err2:
            self.print1(f"{module2_name} is crashing:", err2,color=RED)
            self.print1()
            return

        probab1 = self.standard(dist1)
        probab2 = self.standard(dist2)
        
        if not self.validate(probab1,100):
            self.print1(f"Invalid initial input by {module1_name}")
            probab1 = [33,33,34]
        if not self.validate(probab2,100):
            self.print1(f"Invalid initial input by {module2_name}")
            probab2 = [33,33,34]

        data1,data2 = [],[]
        coin1,coin2 =0,0
        for round in range(0,self.coin_rounds):
            results = self.play(probab1,probab2,module1_name,module2_name)
            data1.append(results[0])
            data2.append(results[1])
            coin1+= results[2]
            coin2+= results[3]
            if(self.log==2):
                print(results[0],results[1])

            try:
                inc1, dec1 = self.call_to_module(module1_name,probab1,data1,data2)
            except Exception as e:
                self.print1(f"Error: update_distribution failed ({module1_name} vs {module2_name})", e)
                inc1, dec1 = [10,0,0],[10,0,0]
            try:
                inc2, dec2 = self.call_to_module(module2_name,probab2,data2,data1)
            except Exception as e:
                self.print1(f"Error: update_distribution failed ({module1_name} vs {module2_name})", e)
                inc2, dec2 = [10,0,0],[10,0,0]

            probab1 = self.update(probab1,self.standard(inc1),self.standard(dec1))
            probab2 = self.update(probab2,self.standard(inc2),self.standard(dec2))
        self.print1(f"{module1_name} gains {YELLOW}{coin1} coins{RESET} \n{module2_name} gains {YELLOW}{coin2} coins{RESET}\n")
    
    def play(self,probab1,probab2,module_name1,module_name2):
        player1,player2 = [0,0,0],[0,0,0]
        win1,win2 =0,0
        coin1,coin2 = 0,0
        for i in range(0,self.internal_rounds):
            throw1 = RPS_Simulator.rps_map[self.fetch(probab1)]
            throw2 = RPS_Simulator.rps_map[self.fetch(probab2)]
            player1[throw1] += 1
            player2[throw2] += 1
            state = (throw1-throw2 +3)%3
            if(state==1):
                win1+=1
                if(throw1==0):
                    win1+=self.extra
            if(state==2):
                win2+=1
                if(throw2==0):
                    win2+=self.extra
        if(win1>win2):
            coin1=1
            self.points[module_name1] +=1
        elif(win1<win2):
            coin2 =1
            self.points[module_name2] +=1
        else:
            pass
        return [player1,player2,coin1,coin2]

    def fetch(self,probab):
        num = randint(1,100)
        if num <= probab[0]:
            return "Rock"
        elif num <= probab[0]+probab[1]:
            return "Paper"
        else:
            return "Scissor"
