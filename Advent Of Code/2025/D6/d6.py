from math import prod
OP_MAP = {"+":sum, "*":prod}

class InputParser():
    def __init__(self, file="input.txt"):
        lines = None
        with open(file) as f:
            lines = f.readlines()
        self.parse(lines)

    def parse(self, lines):
        columnBreakers = [0]
        for i, char in enumerate(lines[-1][1:]):
            if char not in [" ", "\n"]:
                columnBreakers.append(i)
        columnBreakers.append(None)
        strGrid = [[line[s:e] for s, e in zip(columnBreakers[:-1], columnBreakers[1:])] for line in lines[:-1]]
        self.numCols = []
        self.operators = lines[-1].split()
        for xi in range(len(strGrid[0])):
            ci = 1
            col = [[]]
            while True:
                noDigits = True
                for yi in range(len(strGrid)):
                    if len(strGrid[yi][xi]) >= ci and strGrid[yi][xi][-ci] not in [" ", "\n"]:
                        noDigits = False
                        col[-1].append(strGrid[yi][xi][-ci])
                if noDigits and ci != 1:
                    col.pop()
                    self.numCols.append(col)
                    break
                elif not noDigits:
                    col[-1] = int("".join(col[-1]))
                    col.append([])
                ci += 1
        #self.grid = [[int(x) for x in row] for row in strGrid]


def grandTotal(grid, operators):
    return sum((OP_MAP[op]((row[i] for row in grid)) for i, op in enumerate(operators)))

def grandTotal2(numCols, operators):
    return sum((OP_MAP[op](col) for op, col in zip(operators, numCols)))

p = InputParser("input.txt")
#print(grandTotal(p.grid, p.operators))

print(grandTotal2(p.numCols, p.operators))

#1: 3525371263915 correct

#2: 91790955551903649997210028320009574233652707704449066513932818 too high
#   6637343695764 too low
#   6846480843636 correct