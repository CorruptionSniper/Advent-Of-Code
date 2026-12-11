from math import sqrt
import numpy as np

class InputParser():
    def __init__(self, file="input.txt"):
        lines = None
        with open(file) as f:
            lines = f.readlines()
        self.parse(lines)
        
    def parse(self, lines):
        self.adj = []
        for line in lines:
            i, iAdjs = line.strip("\n").split("-")
            i = int(i)
            iAdjs = [int(x) for x in iAdjs.split(",")]
            c = max(i, *iAdjs)
            if len(self.adj) <= c:
                self.adj += [[] for _ in range(c + 1 - len(self.adj))]
            self.adj[i] += iAdjs
            for j in iAdjs:
                self.adj[j].append(i)

def formGrid(adj):
    s = round(sqrt(len([x for x in adj if x])))
    grid = [[-1]*s for _ in range(s)]
    selected = [False]*len(adj)
    #Find the first corner candidate (2 adj nodes).
    for i, iAdjs in enumerate(adj):
        if len(iAdjs) == 2:
            grid[0][0] = i
            selected[i] = True
            break
    #Fill the top row with side candidates.
    for rowI in range(s-1):
        for j in adj[grid[0][rowI]]:
            if not selected[j] and len(adj[j]) <= 3:
                grid[0][rowI+1] = j
                selected[j] = True
    #Fill left-most column.
    adj00 = adj[grid[0][0]]
    t = adj00[0 if adj00[0] != grid[0][1] else 1]
    grid[1][0] = t
    selected[t] = True
    for colI in range(1, s-1):
        for j in adj[grid[colI][0]]:
            if not selected[j] and len(adj[j]) <= 3:
                grid[colI+1][0] = j
                selected[j] = True
    #Fill remainder of grid.
    for i in range(1, s):
        for j in range(1, s):
            t = [x for x in adj[grid[i-1][j]] if not selected[x] and x in adj[grid[i][j-1]]][0]
            grid[i][j] = t
            selected[t] = True
    return grid

def det(v1, v2):
    return v1[0,0] * v2[1,0] - v1[1,0] * v2[0,0]

def alignedGridFind(grid,p1,p2,p3,t):
    p1,p2,p3 = [np.asarray([[x[0]],[x[1]]], dtype=np.float32) for x in [p1,p2,p3]]
    pos = [None]*3
    posT = None
    #Find relative positions of 1, 2, 3.
    for i, row in enumerate(grid):
        for j, n in enumerate(row):
            if 1 <= n <= 3:
                pos[n-1] = np.asarray([[i],[j]], dtype=np.float32)
            elif n == t:
                posT = np.asarray([[i],[j]], dtype=np.float32)

    #Determine triangle orientation using determinants to determine type of orthogonal transformation.
    pd2, pd3 = pos[1] - pos[0], pos[2] - pos[0]
    d2, d3 = p2 - p1, p3 - p1
    preDet = det(pd2, pd3)
    postDet = det(d2, d3)
    refv = -1 if preDet*postDet < 0 else 1
    #Determine orthogonal transformation by solving linear system satifsying:
    #ortMat @ pd2 = d2
    mat = np.asarray([[d2[0,0], -refv*d2[1,0]], [refv*d2[1,0], d2[0,0]]], dtype=np.float32)
    params = np.linalg.solve(mat, pd2)
    ortMat = np.asarray([[params[0,0], -refv*params[1,0]], [params[1,0], refv*params[0,0]]], dtype=np.float32)

    #Find position of 2026
    s = p1 - ortMat @ pos[0]
    return ortMat @ posT + s


p = InputParser("2026/D6/input.txt")
g = formGrid(p.adj)
p = len(g)//2
print(g[p][p])
print(alignedGridFind(g, (47,30), (29,59), (56,35), 2026))

#testInput pos: (11,20), (10,22), (12,20), 7
#input pos: (47,30), (29,59), (56,35), 2026