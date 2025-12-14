class InputParser():
    def __init__(self, file="input.txt"):
        lines = None
        with open(file) as f:
            lines = f.readlines()
        self.parse(lines)
        
    def parse(self, lines):
        self.grid = [list(line.strip('\n')) for line in lines]

def accessibleRolls(grid):
    total = 0
    for y, row in enumerate(grid):
        for x, item in enumerate(row):
            if item == '@' and sum((r[max(x-1, 0):x+2].count('@') for r in grid[max(y-1, 0):y+2])) <= 4:
                total += 1
    return total

def maxAccessibleRolls(grid):
    total = 0
    anyProgress = True
    while anyProgress:
        anyProgress = False
        for y in range(len(grid)):
            for x in range(len(grid[0])):
                if grid[y][x] == '@' and sum((r[max(x-1, 0):x+2].count('@') for r in grid[max(y-1, 0):y+2])) <= 4:
                    grid[y][x] = '.'
                    total += 1
                    anyProgress = True
    return total

print(maxAccessibleRolls(InputParser("input.txt").grid))

#1: 1467 correct
#2: 8484 correct