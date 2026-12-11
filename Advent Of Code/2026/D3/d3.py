class InputParser():
    def __init__(self, file="input.txt"):
        lines = None
        with open(file) as f:
            lines = f.readlines()
        self.parse(lines)
        
    def parse(self, lines):
        self.shape = (len(lines), len(lines[0]))
        self.sparseGrid = [[i for i, c in enumerate(s) if c == "#"] for s in lines]

def countSquares(sg):
    count = 0
    for rI, row in enumerate(sg):
        for i, cI in enumerate(row):
            for cJ in row[i+1:]:
                rJ = rI + cJ - cI
                if rJ >= len(sg):
                    break
                row2 = sg[rJ]
                count += cI in row2 and cJ in row2
    return count

def contains(sg, x, y):
    return 0 <= y < len(sg) and x in sg[y]

def countSquares2(sg):
    count = 0
    for y1, row1 in enumerate(sg):
        for i, x1 in enumerate(row1):
            for y2, row2 in enumerate(sg[:y1]):
                for j, x2 in enumerate(row2):
                    if x2 < x1:
                        continue
                    dx, dy = x2 - x1, y2 - y1
                    count += contains(sg, x1 + dy, y1 - dx) and contains(sg, x2 + dy, y2 - dx)
    return count


p = InputParser("2026/D3/input.txt")
print(countSquares(p.sparseGrid))
print(countSquares2(p.sparseGrid))