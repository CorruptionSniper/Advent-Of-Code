from math import prod
import heapq

class InputParser():
    def __init__(self, file="input.txt"):
        lines = None
        with open(file) as f:
            lines = f.readlines()
        self.parse(lines)
        
    def parse(self, lines):
        self.iDs = [int(x) for x in lines]

def generateOccurances(iDs):
    m = {}
    for iD in iDs:
        if iD not in m:
            m[iD] = 1
        else:
            m[iD] = m[iD] + 1
    return [(v, k) for k, v in m.items()]

def getTopK(occurances, k):
    q = occurances[:k]
    heapq.heapify(q)
    for x in occurances[k:]:
        heapq.heappushpop(q, x)
    return [k for v, k in q]

def getLeastK(occurances, k):
    return getTopK([(-v, k) for v, k in occurances], k)

parser = InputParser("2026/D1/input.txt")
occurances = generateOccurances(parser.iDs)
topK = getTopK(occurances, 3)
print(topK)
print(prod(topK))

leastK = getLeastK(occurances, 3)
print(leastK)
print(prod(leastK))