S = "roygbv"
MAP = {c:i for i, c in enumerate(S)}

class InputParser():
    def __init__(self, file="input.txt"):
        lines = None
        with open(file) as f:
            lines = f.readlines()
        self.parse(lines)
        
    def parse(self, lines):
        self.programs = [[MAP[x] for x in p.strip("\n")] for p in lines]

def calcDist(prog):
    d = 0
    pos = 0
    for i in prog:
        if i <= pos:
            d += len(S)
        pos = i
    d += pos
    return d

def occurances(prog):
    l = [0]*len(S)
    for i in prog:
        l[i] += 1
    return l

def calcDist2(prog):
    l = occurances(prog)
    d = l[0]*len(S)
    pos = 6
    for i in range(len(S)-1,0,-1):
        d += (i + (6 - pos))*(l[i] > 0) + max(l[i] - 1, 0)*len(S)
        pos = i if l[i] > 0 else pos
    return d

p = InputParser("2026/D2/input.txt")
for prog in p.programs:
    print(calcDist(prog))
    print(calcDist2(prog))