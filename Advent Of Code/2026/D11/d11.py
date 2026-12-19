from inequality import *

M, C = 0, 1
L, R = 0, 1

class InputParser():
    def __init__(self, file="input.txt"):
        lines = None
        with open(file) as f:
            lines = f.readlines()
        self.parse(lines)
        
    def parse(self, lines):
        self.ins = [self.parseInstruction(line.strip("\n")) for line in lines]

    def parseInstruction(self, ins):
        opcond = ins.split(" = ")[1].split(" if ")
        op, cond = None, None
        if len(opcond) == 2:
            op, cond = opcond
        else:
            op = opcond[0]
        op = [1, int(op.replace("acc + ", ""))] if "acc + " in op else [-1, int(op.replace(" - acc", ""))]
        if cond:
            cond = [True, int(cond.replace("acc < ", ""))] if "<" in cond else [False, int(cond.replace("acc > ", ""))]
        return [op, cond]

def runInstructions(ins, x):
    for op, cond in ins:
        if cond is None or (x < cond[C] if cond[M] else x > cond[C]):
            x = x*op[M] + op[C]
    return x

def revInstructions(ins, y):
    ys = Inequality((y, y+1))
    #i = 0
    for op, cond in reversed(ins):
        ysn = Inequality()
        for ly, ry in ys:
            c = (1 - op[M])//2
            lx, rx = [op[M]*(ly - op[C]) + c, op[M]*(ry - op[C]) + c][::op[M]]
            regx = Inequality((lx, rx))
            if cond is not None:
                creg = Inequality((-INF, cond[C])) if cond[M] else Inequality((cond[C]+1, INF))
                #Transformation preimage satisfies condition.
                #transRegion = [lx, rx) intersection condition region
                regx.intersection(creg)
                ysn.union(regx)
                #Identity preimage doesn't satisfy condition.
                #idRegion = [ly,ry) setminus condition region
                regy = Inequality((ly, ry))
                regy.setminus(creg)
                ysn.union(regy)
            else:
                ysn.union(regx)
        ys = ysn
        #i += 1
        #print(len(ins)-i, ys)
    return ys

def runInstructionsToIneq(ins, xs):
    q = Inequality()
    ys = set([runInstructions(ins, x) for x in xs])
    for y in ys:
        q.add(y, y+1)
    return q

def elems(ineq):
    s = []
    for l, r in ineq:
        s += range(l, r)
    return s

def rangeLength(ineq):
    s = 0
    for l, r in ineq:
        s += r - l
    return s

def test():
    sols = [412, 415, 416, 421, 422, 423, 424, 429, 430, 433, 438, 441, 442, 447,
        448, 449, 450, 455, 456, 459, 460, 463, 464, 469, 470, 471, 472, 477,
        478, 481, 486, 489, 490, 495, 496, 497, 498, 503, 504, 507]
    for i in range(len(p.ins)+1):
        print(i, runInstructions(p.ins[:i], 420))

p = InputParser("2026/D11/input.txt")

#print(runInstructions(p.ins, 2026))
print(rangeLength(revInstructions(p.ins, 2026)))

"""
Too high: 155439761028584
          155439761028580
420
Expected:
  {[412,413), [415,417), [421,425), [429,431), [433,434), [438,439), [441,443), [447,451), [455,457), [459,460), [460,461), [463,465), [469,473), [477,479), [481,482), [486,487), [489,491), [495,499), [503,505), [507,508)}
0 {[412,413), [415,417), [421,425), [429,431), [433,434), [438,439), [441,443), [447,451), [455,457), [459,461),            [463,465), [469,473), [477,479), [481,482), [486,487), [489,491), [495,499), [503,505), [507,508)}
1 {[460,461), [463,465), [469,473), [477,479), [481,482), [486,487), [489,491), [495,499), [503,505), [507,508)}
2 {[1031,1032), [1034,1036), [1040,1044), [1048,1050), [1052,1053), [1057,1058), [1060,1062), [1066,1070), [1074,1076), [1078,1079)}
3 {[1031,1032), [1034,1036), [1040,1044), [1048,1050), [1052,1053)}
4 {[1544,1545), [1547,1549), [1553,1557), [1561,1563), [1565,1566)}
5 {[1544,1545), [1547,1549), [1553,1555), [1557,1558)}
6 {[2380,2381), [2383,2385), [2389,2391), [2393,2394)}
7 {[2380,2381), [2383,2384), [2384,2385)}
8 {[2380,2381), [2384,2386)}
9 {[2384,2386)}
10 {[2384,2386)}
11 {[2385,2386)}
12 {[2026,2027)}
"""
