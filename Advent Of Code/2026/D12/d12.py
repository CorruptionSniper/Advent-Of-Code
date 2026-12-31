from collections import deque
from math import pow
from heapdict import heapdict
import heapq
from dataclasses import dataclass, field
from typing import Any

MAX = (1 << 63) - 1

OBJ, PRIO = 0, 1

X, Y = 0, 1
R, L, D, U = 0, 1, 2, 3

class InputParser():
    def __init__(self, file="input.txt"):
        lines = None
        with open(file) as f:
            lines = f.readlines()
        self.parse(lines)
        
    def parse(self, lines):
        self.roomNames = []
        self.recRooms = {}
        self.munRooms = {}
        roomName = None
        recRoom = None
        numRoom = None
        for line in lines:
            if line == "\n":
                continue
            if line.startswith("Room"):
                if roomName:
                    self.roomNames.append(roomName)
                    self.recRooms[roomName] = recRoom
                    self.munRooms[roomName] = numRoom
                roomName = line[6]
                recRoom = []
                numRoom = []
            elif "#" in line or "." in line:
                numRoom.append(line.strip("\n"))
            else:
                recRoom.append(line.strip("\n"))
        self.roomNames.append(roomName)
        self.recRooms[roomName] = recRoom
        self.munRooms[roomName] = numRoom

def di(si, ti):
    return (abs(ti - si) if si is not None and ti is not None else 0)

def lbDist(s, t):
    return di(s[X], t[X]) + di(s[Y], t[Y])

def sign(x):
    return max(min(x,1),-1)

def add(p1, p2):
    return (p1[X] + p2[X], p1[Y] + p2[Y])

@dataclass(order=True)
class PrioritizedItem:
    priority: int
    item: Any=field(compare=False)

class WTAdjIter:
    dim = None

    def __init__(self, recExp, cur, t):
        assert recExp > 0
        n0 = self.dim[0]
        hn0 = self.dim[0]//2
        x, y = cur
        ns = self.dim[recExp-1]
        cx = x//ns
        cy = y//ns
        lines = []
        if x % n0 == 0:
            #     V0     V1     V2
            # H0  F--bt--v--ft--7
            #    btv    ctv    ftv
            #    bbv    cbv    fbv
            # H1  L--bb--^--fb--J
            V0, V1, V2 = x-ns, x, x+ns
            H0, H1 = cy*ns, (cy+1)*ns
            hasfrontChar = cx < n0
            hasbackChar = cx > 0
            fcxy = (cx, cy)
            bcxy = (cx-1, cy)
            ctv1 = ((V1,y-n0), (V1,H0), U, fcxy)
            cbv1 = ((V1,y+n0), (V1,H1), D, fcxy)
            ctv2 = ((V1,y-n0), (V1,H0), U, bcxy)
            cbv2 = ((V1,y+n0), (V1,H1), D, bcxy)
            ftv =  ((V2,y),    (V2,H0), U, fcxy)
            fbv =  ((V2,y+n0), (V2,H1), D, fcxy)
            btv =  ((V0,y),    (V0,H0), U, bcxy)
            bbv =  ((V0,y+n0), (V0,H1), D, bcxy)
            ft =   ((V1+hn0,H0),   (V2,H0), R, fcxy)
            fb =   ((V1+hn0,H1),   (V2,H1), R, fcxy)
            bt =   ((V1-hn0-1,H0),   (V0,H0), L, bcxy)
            bb =   ((V1-hn0-1,H1),   (V0,H1), L, bcxy)
            if hasfrontChar:
                lines += [ctv1, cbv1, ftv, fbv, ft, fb]
            if hasbackChar:
                lines += [ctv2, cbv2, btv, bbv, bt, bb]
        else:
            #     V1     V2
            # H0  F-bt-ft-7
            #    btv     ftv
            # H1  >-bc-fc-<
            #    bbv     fbv 
            # H2  L-bb-fb-J
            hastopChar = cy > 0
            hasbottomChar = cy < n0
            tcxy = (cx, cy-1)
            bcxy = (cx, cy)
            V1, V2 = cx*ns, (cx+1)*ns
            H0, H1, H2 = y-ns,y,y+ns
            bc1 =  ((x-n0,H1), (V1,H1), L, tcxy)
            fc1 =  ((x+n0,H1), (V2,H1), R, tcxy)
            bc2 =  ((x-n0,H1), (V1,H1), L, bcxy)
            fc2 =  ((x+n0,H1), (V2,H1), R, bcxy)
            bt =   ((x,H0),    (V1,H0), L, tcxy)
            ft =   ((x,H0), (V2,H0), R, tcxy)
            bb =   ((x,H2),    (V1,H2), L, bcxy)
            fb =   ((x,H2), (V2,H2), R, bcxy)
            ftv =  ((V2,H1-hn0-1),   (V2,H0), U, tcxy)
            btv =  ((V1,H1-hn0-1),   (V1,H0), U, tcxy)
            fbv =  ((V2,H1+hn0),   (V2,H2), D, bcxy)
            bbv =  ((V1,H1+hn0),   (V1,H2), D, bcxy)
            if hastopChar:
                lines += [bc1, fc1, bt, ft, btv, ftv]
            if hasbottomChar:
                lines += [bc2, fc2, bb, fb, fbv, bbv]
        self.cur = cur
        self.t = t
        self.d = [(n0, 0), (-n0, 0), (0, n0), (0, -n0)]
        self.h = [PrioritizedItem(lbDist(cur, line[0]) + lbDist(line[0], self.t), line) for line in lines if self.valid(*line)]
        heapq.heapify(self.h)

    def __iter__(self):
        return self

    def __next__(self):
        if not self.h:
            raise StopIteration()
        pi = heapq.heappop(self.h)
        lbCurAdjTLength = pi.priority
        start, end, di, charCoords = pi.item
        nstart = add(start, self.d[di])
        if self.valid(nstart, end, di):
            heapq.heappush(self.h, PrioritizedItem(lbDist(self.cur, nstart) + lbDist(nstart, self.t), (nstart, end, di, charCoords)))
        assert start[X] >= 0
        return start, charCoords, lbCurAdjTLength

    def __len__(self):
        return len(self.h)

    def peekPriority(self):
        return self.h[0].priority

    def valid(self, start, end, di, *args):
        i, s = di >> 1, 1-2*(di & 1)
        return start[i]*s < end[i]*s

def normalise(p, d):
    x, y = p
    if x is not None:
        x %= d
    if y is not None:
        y %= d
    return (x, y)

class WorkshopTraversal:
    def __init__(self, roomNames, recRooms, munRooms, maxRecExp=8):
        #Stores the minimum distances between the entrances of (recExp, character, e1, e2).
        self.mem = {}
        self.roomNames = roomNames
        self.recRooms = recRooms
        self.munRooms = munRooms
        self.visited = None
        n = len(next(iter(self.munRooms.values())))
        self.dim = [round(pow(n, i)) for i in range(1, maxRecExp+2)]
        WTAdjIter.dim = self.dim
        self.initBaseCases()

    def initBaseCases(self):
        for c in self.roomNames:
            munRoom = self.munRooms[c]
            n = self.dim[0]
            nh = n//2
            entrances = [(0, nh), (nh, 0), (n, nh), (nh, n)]
            for j, e in enumerate(entrances[:-1]):
                ep = (min(e[X],n-1), min(e[Y],n-1))
                q = deque([ep])
                d = [[None]*n for _ in range(n)]
                d[ep[Y]][ep[X]] = 0
                while q:
                    x, y = q.popleft()
                    for xn, yn in [(x+1,y),(x-1,y),(x,y+1),(x,y-1)]:
                        if 0 <= xn < n and 0 <= yn < n and d[yn][xn] is None and munRoom[yn][xn] == ".":
                            q.append((xn, yn))
                            d[yn][xn] = d[y][x]+1
                for xn, yn in entrances[j+1:]:
                    xp, yp = min(xn,n-1), min(yn,n-1)
                    dist = d[yp][xp] or MAX
                    if dist != MAX and min(xn, yn) != 0:
                        dist += 1
                    iD = (0, c, e, (xn, yn))
                    self.mem[iD] = dist
                    iD = (0, c, (xn, yn), e)
                    self.mem[iD] = dist

    def minLateralTarversal(self, recExp):
        return self.dist(recExp, 'T', (0, None), (self.dim[recExp], None))

    def dist(self, recExp, char, s, t):
        assert recExp >= 0
        #Normalise coordinates
        n = self.dim[recExp]
        iD = (recExp, char, s, t)
        if iD in self.mem:
            return self.mem[iD]
        assert recExp > 0
        #Conservative adjecent node exploring A* algorithm.
        visited = set()
        curLength = {}
        q = heapdict()
        n0 = self.dim[0]
        if s == (0, None):
            for y in range(n0//2, n, n0):
                q[(0,y)] = PrioritizedItem(n, None)
                curLength[(0,y)] = 0
        else:
            q[s] = PrioritizedItem(n, None)
            curLength[s] = 0
        cur = None
        isPacked = lambda x : isinstance(x[0], tuple)
        while len(q):
            cur, prioItem = q.popitem()
            if lbDist(cur, t) == 0:
                self.mem[iD] = curLength[cur]
                print(iD, self.mem[iD])
                return self.mem[iD]
            adjIter = prioItem.item
            curL = curLength[cur]
            visited.add(cur)
            for adjInfo in (adjIter or (adjIter := WTAdjIter(recExp, cur, t))):
                adj, adjCharCoords, lbCurAdjTLength = adjInfo
                if adj in visited:
                    continue
                curToAdjLbLength = curL + lbCurAdjTLength
                cx, cy = adjCharCoords
                adjChar = self.recRooms[char][cy][cx]
                adjLength = curLength[cur] + self.dist(recExp-1, adjChar, self.toCharCoords(cur, adjCharCoords, recExp), self.toCharCoords(adj, adjCharCoords, recExp))
                if adjLength < curLength.get(adj, MAX):
                    curLength[adj] = adjLength
                    q[adj] = PrioritizedItem(adjLength + lbDist(adj, t), None)
                if len(q) and len(adjIter) and q.peekitem()[PRIO].priority < adjIter.peekPriority():
                    q[cur] = PrioritizedItem(curToAdjLbLength, adjIter)
                    break
        self.mem[iD] = MAX
        print(iD, self.mem[iD])
        return self.mem[iD]

    def same(self, s, t):
        return lbDist(s, t) == 0

    def toCharCoords(self, p, c, recExp):
        return (p[X] - c[X]*self.dim[recExp-1], p[Y] - c[Y]*self.dim[recExp-1])


#TODO: Optimise to prune dead-end blocks.
# - Before determining distance, determine if a block is a dead end,
#   By doing determining if all edge blocks are dead ends in the rec-exp state.
# - Then return early if target is unreachable, perform bfs from start blocks.
p = InputParser("2026/D12/testInput.txt")
w = WorkshopTraversal(p.roomNames, p.recRooms, p.munRooms)
print(w.minLateralTarversal(8))