from math import prod
from itertools import product

TRAVERSABLE = "@S."
ROBOT, SHELTER, PATH, CRYSTAL = "@S.#"
X, Y = 0, 1

class InputParser():
    def __init__(self, file="input.txt"):
        lines = None
        with open(file) as f:
            lines = f.readlines()
        self.parse(lines)
        
    def parse(self, lines):
        self.grids = [[]]
        for line in lines:
            line = line.strip("\n")
            if line:
                self.grids[-1].append(line)
            else:
                self.grids.append([])

def findCoords(grid, symbol):
    startCoords = []
    for y, row in enumerate(grid):
        for x, c in enumerate(row):
            if c == symbol:
                startCoords.append((x, y))
    return startCoords

def getLeastMoves(grid):
    N, M = len(grid), len(grid[0])
    startCoords = findCoords(grid, ROBOT)
    pathLengths = []
    visited = [[False]*M for _ in range(N)]
    for x0, y0 in startCoords:
        l = 1
        visited[y0][x0] = True
        q = [(x0, y0)]
        qn = []
        foundShelter = False
        while not foundShelter:
            if not len(q):
                q = qn
                qn = []
                l += 1
            x, y = q.pop()
            coords = [(x-1, y), (x+1, y), (x, y+1), (x, y-1)]
            for xn, yn in coords:
                if 0 <= xn < M and 0 <= yn < N and (t := grid[yn][xn]) in TRAVERSABLE and not visited[yn][xn]:
                    foundShelter |= t == SHELTER
                    qn.append((xn, yn))
                    visited[yn][xn] = True
        pathLengths.append(l)
    return pathLengths

def getDistanceMap(grid, target):
    N, M = len(grid), len(grid[0])
    endCoords = findCoords(grid, target)
    distMap = [[None]*M for _ in range(N)]
    pathLengths = []
    for x0, y0 in endCoords:
        l = 1
        distMap[y0][x0] = 0
        q = [(x0, y0)]
        qn = []
        while len(q) or len(qn):
            if not len(q):
                q = qn
                qn = []
                l += 1
            x, y = q.pop()
            coords = [(x+1, y), (x, y+1), (x-1, y), (x, y-1)]
            for xn, yn in coords:
                if 0 <= xn < M and 0 <= yn < N and (t := grid[yn][xn]) in TRAVERSABLE and distMap[yn][xn] is None:
                    qn.append((xn, yn))
                    distMap[yn][xn] = l
        pathLengths.append(l)
    return distMap

def getLeastSimultaneousMoves1(grid):
    startCoords = findCoords(grid, ROBOT)
    l = 1
    visited = set(tuple(startCoords))
    q = [startCoords]
    qn = []
    allFoundShelter = False
    while not allFoundShelter:
        if not len(q):
            q = qn
            qn = []
            l += 1
            print(len(visited))
        coords = q.pop()
        for dx, dy in [(1,0), (0,1), (-1,0), (0,-1)]:
            nextCoords = tuple(((xn, yn) if grid[yn := y + dy][xn := x + dx] in TRAVERSABLE else (x, y) for x, y in coords))
            if nextCoords not in visited:
                allFoundShelter = all((grid[yn][xn] == SHELTER for xn, yn in nextCoords))
                if allFoundShelter:
                    break
                qn.append(nextCoords)
                visited.add(nextCoords)
    return l

def ind(g, c):
    return g[c[Y]][c[X]]

#Metric of the new state making progress towards its goal, either
#by making any of the states get closer to the goal, or one of the states
#reaches an unvisited point in the grid.
def improvedMetric(nextCoords, coords, distMap, visitedGrid):
    b = any((ind(distMap, c) > ind(distMap, cn) or not ind(visitedGrid, cn) for cn, c in zip(nextCoords, coords)))
    return b

def getLeastSimultaneousMoves2(grid):
    N, M = len(grid), len(grid[0])
    startCoords = findCoords(grid, ROBOT)
    distMap = getDistanceMap(grid, SHELTER)
    visitedGrid = [[False]*M for _ in range(N)]
    visitedState = set(tuple(startCoords))
    l = 1
    q = [startCoords]
    qn = []
    allFoundShelter = False
    while not allFoundShelter:
        if not len(q):
            q = qn
            qn = []
            l += 1
            print(f"{l}:{len(visitedState)}")
        coords = q.pop()
        for dx, dy in [(1,0), (0,1), (-1,0), (0,-1)]:
            nextCoords = tuple(((xn, yn) if grid[yn := y + dy][xn := x + dx] in TRAVERSABLE else (x, y) for x, y in coords))
            if nextCoords not in visitedState and improvedMetric(nextCoords, coords, distMap, visitedGrid):
                allFoundShelter = all((grid[yn][xn] == SHELTER for xn, yn in nextCoords))
                if allFoundShelter:
                    break
                for xn, yn in nextCoords:
                    visitedGrid[yn][xn] = True
                qn.append(nextCoords)
                visitedState.add(nextCoords)
    return l

def valid(x, y, grid):
    return grid[y][x] in TRAVERSABLE


def forwardMoves(coords, grid):
    return (tuple(((xn, yn) if valid(xn := x + dx, yn := y + dy, grid) else (x, y) for x, y in coords))
            for dx, dy in [(1,0), (0,1), (-1,0), (0,-1)])

def backwardMoves(coords, grid):
    l = []
    for dx, dy in [(1,0), (0,1), (-1,0), (0,-1)]:
        l += list(product(*[([(x, y)] if not valid(x + dx, y + dy, grid) else []) + ([(xn, yn)] if valid(xn := x - dx, yn := y - dy, grid) else []) for x, y in coords]))
    return map(tuple, l)

def reachInMax(coords, distMap, maxSteps):
    return all((distMap[y][x] <= maxSteps for x, y in coords))

#For version (3) try simulation both forward and backwards.
class Navigator:
    def __init__(self, grid, maxL, isForward=True):
        N, M = len(grid), len(grid[0])
        self.start = ROBOT if isForward else SHELTER
        self.target = SHELTER if isForward else ROBOT
        self.grid = grid
        self.startCoords = findCoords(grid, self.start)
        self.distMap = getDistanceMap(grid, self.target)
        self.visitedGrid = [[False]*M for _ in range(N)]
        self.W = self.startCoords[1][X] - self.startCoords[1][Y]
        self.H = N - 2
        self.visitedState = set([self.toID(self.startCoords)])
        self.q = [self.startCoords]
        self.qn = []
        self.getNextCoords = forwardMoves if isForward else backwardMoves
        self.maxL = maxL
        self.l = 0

    def __next__(self):
        while len(self.q):
            coords = self.q.pop()
            pass
            #Implement proper step reversal.
            for nextCoords in self.getNextCoords(coords, self.grid):
                iD = self.toID(nextCoords)
                if iD not in self.visitedState and reachInMax(nextCoords, self.distMap, self.maxL - self.l) and improvedMetric(nextCoords, coords, self.distMap, self.visitedGrid):
                    for xn, yn in nextCoords:
                        self.visitedGrid[yn][xn] = True
                    self.qn.append(nextCoords)
                    self.visitedState.add(iD)
        self.q = self.qn
        self.qn = []
        self.l += 1

    def toID(self, coords):
        iD = 0
        p = 1
        for i, xy in enumerate(coords):
            x, y = xy
            iD += p*(x - i*self.W - 1 + (y - 1)*self.W)
            p *= self.W*self.H
        return iD

def getLeastSimultaneousMoves3(grid, maxL):
    startNav = Navigator(grid, maxL, True)
    endNav = Navigator(grid, maxL, False)
    l = 0
    while not startNav.visitedState & endNav.visitedState:
        if l == maxL:
            return None
        next(startNav if len(startNav.visitedState) <= 20*len(endNav.visitedState) else endNav)
        l += 1
        print(f"{l}:{len(startNav.visitedState)}, {len(endNav.visitedState)}")
    return l

def autoGetLeastSimMoves3(grids):
    p = 1
    for grid in grids:
        n = 1
        t = None
        while t is None:
            t = getLeastSimultaneousMoves3(grid, n*n)
            n += 1
        p *= t
    return p

p = InputParser("2026/D10/input.txt")
#print(prod((sum(getLeastMoves(grid)) for grid in p.grids)))
print(autoGetLeastSimMoves3(p.grids))
"""
testInput:
1 - 21
2 - 16
3 - 34

input:
1 - 26
2 - 24
3 - 32
4 - 84
5 - 411
"""