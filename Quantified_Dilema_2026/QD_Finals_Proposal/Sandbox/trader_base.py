from  abc import ABC, abstractmethod
import csv
import os
import subprocess
import time

class TraderBase(ABC):

    def __init__(self):
        self.data_location = ["app/data/Stock1.csv"]

    def get_data(self , path: str) -> str:
        with open( path , "r") as f:
            reader = csv.DictReader(f)
            return [{"HIGH": float(r["HIGH"]), "LOW": float(r["LOW"]),"VOLUME": float(r["VOLUME"]),}for r in reader]          
    
    @abstractmethod
    def make_trade(self,asset: dict[str, int],cash: int) -> dict[str, list[int,int]]:
        """
        Return format:
        {
          "ASSET": [qty:int, price:int]
        }
        qty > 0  -> buy
        qty < 0  -> sell
        """
        pass





