import faulthandler; faulthandler.enable()

from pysat.formula import CNFPlus
from pysat.solvers import Solver
from pysat.card import *

from disjointSet import DisjointSet


SYMBOLS = "#.|-F7LJ"

CIRC_SYM = "|-F7LJ"
SYM_INDEX = {c:i for i, c in enumerate(CIRC_SYM)}

ANY = set("|-F7LJ")

N_DIRS = 4

LEFT  = set("-7J")
RIGHT = set("-FL")
UP    = set("|LJ")
DOWN  = set("|F7")

L, R, U, D = 0, 1, 2, 3
L_BIT, R_BIT, U_BIT, D_BIT = [1 << i for i in range(N_DIRS)]
DIR_BITS = [1 << i for i in range(N_DIRS)]
OPP = lambda x : x ^ 1

SYM_DIR = {c:sum((1 << i for i, group in enumerate([LEFT, RIGHT, UP, DOWN]) if c in group)) for c in CIRC_SYM} | {"#":0}
DIR_TO_SYM = {i:c for c, i in SYM_DIR.items()} | {0:"#",15:"."}

NEED, CAN, CANT = 1, 0, -1

PRINT_TIME = {c:v for v, c in zip([2, 3, 5, 7, 11, 13], "|-F7LJ")}

HOR_MULT = 1000

X, Y = 0, 1

class InputParser():
    def __init__(self, file="input.txt"):
        lines = None
        with open(file) as f:
            lines = f.readlines()
        self.parse(lines)
        
    def parse(self, lines):
        self.grid = [list(line.strip("\n")) for line in lines]

class Fixer1():
    def __init__(self, grid):
        self.N, self.M = len(grid), len(grid[0])
        self.grid = grid

    def tryFix(self, x, y):
        v = lambda c, d : 0 <= c < self.M and 0 <= d < self.N
        ce = lambda c, d : "?" if not v(c, d) else self.grid[d][c]
        detPos = lambda c, d, s : NEED  if (t := ce(c, d)) in s else CAN if t in "." else CANT
        l = detPos(x-1, y, RIGHT)
        r = detPos(x+1, y, LEFT)
        u = detPos(x, y-1, DOWN)
        d = detPos(x, y+1, UP)
        sel = None
        if [l, r, u, d].count(NEED) >= 2:
            sel = lambda v, pos : pos if v == NEED else ANY
        elif [l, r, u, d].count(CANT) >= 2:
            sel = lambda v, pos : ANY - pos if v == CANT else ANY
        else:
            return "?" 
        possible = sel(l, LEFT) & sel(r, RIGHT) & sel(u, UP) & sel(d, DOWN)
        return list(possible)[0]

    def partialFix(self):
        anyFixes = True
        while anyFixes:
            anyFixes = False
            for y in range(self.N):
                for x in range(self.M):
                    if self.grid[y][x] != ".":
                        continue
                    elem = self.tryFix(x, y)
                    if elem != "?":
                        self.grid[y][x] = elem
                        anyFixes = True
        return self.grid

class Fixer2(Fixer1):
    def __init__(self, grid):
        self.N, self.M = len(grid), len(grid[0])
        self.grid = grid
        self.mutableGrid = [[True]*self.M for _ in range(self.N)]
        self.disjointLoops = None
        self.cnf = CNFPlus()
        self.solver = None

    def pvar(self, dir, x, y):
        return 1 + dir + x*N_DIRS + y*N_DIRS*self.M

    def fullyFix(self):
        self.partialFix()
        self.initialiseSolver()
        self.runSolver()
        return self.grid

    def partialFix(self):
        super().partialFix()
        for y in range(self.N):
            for x in range(self.M):
                if self.grid[y][x] != ".":
                    self.mutableGrid[y][x] = False

    def initialiseSolver(self):
        self.preventTinyLoop()
        for y in range(self.N):
            for x in range(self.M):
                if (t := self.grid[y][x]) == ".":
                    self.init(x, y)
                    self.constrain(x, y)
                else:
                    self.add(t, x, y)

    def preventTinyLoop(self):
        #Prevent 2x2 loops from being formed.
        for y in range(self.N-1):
            for x in range(self.M-1):
                self.cnf.append(
                    [-self.pvar(D, x, y), -self.pvar(R, x, y),
                     -self.pvar(D, x+1, y), -self.pvar(L, x+1, y),
                     -self.pvar(U, x, y+1), -self.pvar(R, x, y+1),
                     -self.pvar(U, x+1, y+1), -self.pvar(L, x+1, y+1)]
                )

    def add(self, t, x, y):
        dirs = SYM_DIR[t]
        #Specifies the directions the symbol flows and doesn't flow.
        for i in range(N_DIRS):
            self.cnf.append([(1 if dirs & DIR_BITS[i] else -1)*self.pvar(i, x, y)])

    def init(self, x, y):
        #(x, y) has at most 2 directions of flow.
        """self.cnf.append([[self.pvar(i, x, y) for i in range(N_DIRS)], 2], is_atmost=True)
        #(x, y) has at most 2 directions of not flow.
        self.cnf.append([[-self.pvar(i, x, y) for i in range(N_DIRS)], 2], is_atmost=True)"""
    
        #(x, y) has at exactly 2 directions of flow.
        self.cnf.extend(CardEnc.equals([self.pvar(i, x, y) for i in range(N_DIRS)], 2, encoding=EncType.native))

    def constrain(self, x, y):
        v = lambda c, d : 0 <= c < self.M and 0 <= d < self.N
        e = lambda c, d : self.grid[d][c]
        ce = lambda c, d : "?" if not v(c, d) else e(c, d)
        detPos = lambda c, d, s : NEED  if (t := ce(c, d)) in s else CAN if t in "." else CANT
        l = detPos(x-1, y, RIGHT)
        r = detPos(x+1, y, LEFT)
        u = detPos(x, y-1, DOWN)
        d = detPos(x, y+1, UP)
        for i, pos, t in zip(range(N_DIRS), [l, r, u, d], [(x-1, y), (x+1, y), (x, y-1), (x,y+1)]):
            if pos == NEED:
                #Force flow True.
                self.cnf.append([self.pvar(i, x, y)])
            elif pos == CANT:
                #Force flow False.
                self.cnf.append([-self.pvar(i, x, y)])
            else:
                #Flow out implies target flow in.
                self.cnf.append([-self.pvar(i, x, y), self.pvar(OPP(i), *t)])

    def runSolver(self):
        with Solver(name='mc', bootstrap_with=self.cnf) as self.solver:
            while True:
                if not self.solver.solve():
                    raise Exception("Unable to get satisfying assignment.")
                model = self.solver.get_model()
                self.gridDirs = [1*(x > 0) for x in model]
                self.updateGrid()
                if self.formSingleLoop():
                    break
        self.updateGrid()

    def formSingleLoop(self):
        #Find initial disjoint loops.
        self.disjointLoops = DisjointSet(self.M*self.N)
        blocks = 0
        for y in range(self.N):
            for x in range(self.M):
                if self.grid[y][x] != "#":
                    dirs = self.getDirsOf(x, y)
                    if dirs & R_BIT:
                        self.loopConnect((x, y), (x+1, y))
                    if dirs & D_BIT:
                        self.loopConnect((x, y), (x, y+1))
                else:
                    blocks += 1
        loops = self.disjointLoops.unique - blocks
        print(loops)
        if loops == 1:
            return True
        #Add clauses to prevent the same loop from being formed again.
        for loop in self.disjointLoops.toList():
            #Skip blockades, which are loops of length 1.
            if len(loop) == 1:
                continue
            c = []
            for s in loop:
                x, y = self.fromCoord(s)
                dirs = self.getDirsOf(x, y)
                c += [-self.pvar(i, x, y) for i in range(N_DIRS) if dirs & (1 << i)]
            self.solver.add_clause(c)
        return False

    def updateGrid(self):
        for y in range(self.N):
            for x in range(self.M):
                dirs = self.getDirsOf(x, y)
                self.grid[y][x] = DIR_TO_SYM[dirs]
    
    def loopConnect(self, xy1, xy2):
        self.disjointLoops.union(self.toCoord(*xy1), self.toCoord(*xy2))

    def loopRep(self, x, y):
        return self.disjointLoops.repOf(self.toCoord(x, y))

    def fromCoord(self, c):
        y, x = divmod(c, self.M)
        return x, y

    def toCoord(self, x, y):
        return x + self.M*y
    
    def getDirsOf(self, x, y):
        return sum((self.gridDirs[self.pvar(i, x, y)-1] << i for i in range(N_DIRS)))

    def setDirOf(self, x, y, dir):
        for i in range(N_DIRS):
            self.gridDirs[self.pvar(i, x, y)-1] = (dir >> i) & 1

    def getLoopGrid(self):
        SPACE = 4
        distLoops = {}
        for y in range(self.N):
            for x in range(self.M):
                if self.grid[y][x] != "#":
                    t = self.disjointLoops.repOf(self.toCoord(x, y))
                    if t not in distLoops:
                        distLoops[t] = len(distLoops)
        return [[f"{distLoops[self.disjointLoops.repOf(self.toCoord(x, y))]:{SPACE}}" if self.grid[y][x] != "#" else f"{'#':>{SPACE}}"
                 for x in range(self.M)] for y in range(self.N)]

    def isSingleLoop(self):
        #Find initial disjoint loops.
        self.disjointLoops = DisjointSet(self.M*self.N)
        blocks = 0
        for y in range(self.N):
            for x in range(self.M):
                if self.grid[y][x] != "#":
                    dirs = SYM_DIR[self.grid[y][x]]
                    if dirs & R_BIT:
                        self.loopConnect((x, y), (x+1, y))
                    if dirs & D_BIT:
                        self.loopConnect((x, y), (x, y+1))
                else:
                    blocks += 1
        loops = self.disjointLoops.unique - blocks
        return loops == 1

def calcPrintTime(grid):
    N, M = len(grid), len(grid[0])
    total = 0
    for y in range(N):
        for x in range(M):
            if (t := grid[y][x]) in ANY:
                posFactor = 1 + x*HOR_MULT + y
                total += PRINT_TIME[t]*posFactor
    return total

def toString(grid):
    return "\n".join(["".join(row) for row in grid])

def printGrid(grid):
    print(toString(grid))

p = InputParser("2026/D9/input.txt")
f = Fixer2(p.grid)
g = f.fullyFix()
printGrid(g)
print(calcPrintTime(g))
with open("2026/D9/out.txt", "w+") as fw:
    fw.writelines(toString(g))

"""p = InputParser("2026/D9/ans.txt")
f = Fixer2(p.grid)
print(f.isSingleLoop())
print(calcPrintTime(f.grid))"""
#8718482483