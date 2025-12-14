OFF, ON = '.', '#'
from itertools import combinations
from math import ceil
import scipy.optimize as spo

class InputParser():
    def __init__(self, file="input.txt"):
        lines = None
        with open(file) as f:
            lines = f.readlines()
        self.parse(lines)

    def parse(self, lines):
        self.indicators = [line[1:line.index(']')] for line in lines]
        self.machineWirings = [sorted(
                                        [tuple([int(x) 
                                         for x in buttonWiring.strip('()').split(',')]) 
                                        for buttonWiring in line[line.index('('):line.rindex(')')+1].split()]
                               , key=lambda x:len(x))
                              for line in lines]
        self.joltageRequirements = [[int(x) for x in line[line.rindex('{')+1:line.rindex('}')].split(',')] for line in lines]
        
        self.binIndicators = [xorSum((1 << i for i, bStatus in enumerate(indicator) if bStatus == ON)) 
                              for indicator in self.indicators]
        self.binMachineWirings = [[xorSum((1 << i for i in buttonWiring))
                                 for buttonWiring in buttonWirings]
                                 for buttonWirings in self.machineWirings]
        
        self.byteMachineWirings = [[xorSum((1 << (i*8) for i in buttonWiring))
                                 for buttonWiring in buttonWirings]
                                 for buttonWirings in self.machineWirings]
        self.byteJoltageRequirements = [xorSum((t << (i*8) for i, t in enumerate(joltageRequirement))) 
                                        for joltageRequirement in self.joltageRequirements]

def xorSum(arr):
    r = 0
    for x in arr:
        r |= x
    return r

def xorSum(arr):
    r = 0
    for x in arr:
        r ^= x
    return r

def switchOnMinimum(binIndicators, binMachineWirings):
    minButtonPresses = 0
    for indicator, buttonWirings in zip(binIndicators, binMachineWirings):
        for n in range(1, len(buttonWirings)+1):
            if any((xorSum(comb) == indicator for comb in combinations(buttonWirings, n))):
                minButtonPresses += n
                break
    return minButtonPresses

def joltageLevelsMinimum(machineWirings, joltageLevels):
    minButtonPresses = 0
    i = 0
    for buttonWirings, joltageLevel in zip(machineWirings, joltageLevels):
        stack = [(0, list(joltageLevel))]
        dp = set([tuple(joltageLevel)])
        while any(stack[-1][1]):
            curPresses, curJl = stack[-1]
            curPresses += 1
            stack.pop()
            stack += [(curPresses, res) for wiring in buttonWirings 
                      if (res := sub(curJl, wiring)) is not None 
                         and (tres := tuple(res)) not in dp 
                         and (not dp.add(tres))]
        minButtonPresses += stack[-1][0]
        i += 1
        print(i)
    return minButtonPresses

def sub(jl1, jl2):
    rjl = jl1.copy()
    for i in jl2:
        rjl[i] -= 1
        if rjl[i] < 0:
            return None
    return rjl

def byteJoltageLevelsMinimum(byteMachineWirings, byteJoltageLevels):
    minButtonPresses = 0
    j = 0
    for buttonWirings, joltageLevels in zip(byteMachineWirings, byteJoltageLevels):
        stack = [(0, joltageLevels)]
        dp = set([joltageLevels])
        while stack[-1][1]:
            curPresses, curJl = stack[-1]
            stack.pop()
            curPresses += 1
            stack += [(curPresses, new) for wiring in buttonWirings 
                    if (new := curJl - wiring) >= 0 
                       and not any((((new >> i) & 255) == 255) for i in range(0, 81, 8)) 
                       and new not in dp 
                       and (not dp.add(new))]
        minButtonPresses += stack[-1][0]
        j += 1
        print(j)
    return minButtonPresses

def simplexJoltageLevelsMinimum(machineWirings, joltageRequirements):
    minButtonPresses = 0
    i = 1
    for buttonWirings, joltageLevels in zip(machineWirings, joltageRequirements):
        lc = spo.LinearConstraint(
                    A=[[1*(i in wiring) for wiring in buttonWirings] for i in range(len(joltageLevels))],
                    lb=joltageLevels, ub=joltageLevels)
        bounds = spo.Bounds(lb=0)
        res = spo.milp(c=[1]*len(buttonWirings),
                       constraints=lc,
                       integrality=1,
                       bounds=bounds)
        print(i, [int(x) for x in res.x])
        minButtonPresses += int(res.fun)
        i += 1
    return minButtonPresses

p = InputParser("input.txt")
#print(switchOnMinimum(p.binIndicators, p.binMachineWirings))
#print(joltageLevelsMinimum(p.machineWirings, p.joltageRequirements))
#print(byteJoltageLevelsMinimum(p.byteMachineWirings, p.byteJoltageRequirements))
print(simplexJoltageLevelsMinimum(p.machineWirings, p.joltageRequirements))

#1: 457 correct
#2: 17561 too low
#   17569 too low
#   16736 too low
#   17576 correct