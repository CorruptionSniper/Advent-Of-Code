import numpy as np

class InputParser():
    def __init__(self, file="input.txt"):
        lines = None
        with open(file) as f:
            lines = f.readlines()
        self.parse(lines)
        
    def parse(self, lines):
        self.relations = [x.strip("\n") for x in lines]

def add(a, b):
    return (a[0] + b[0], a[1] + b[1])

def midpoint(a, b):
    return ((a[0] + b[0])//2, (a[1] + b[1])//2)

def fromMidpoint(m, b):
    return (2*m[0] - b[0], 2*m[1] - b[1])

class Relations():
    def __init__(self, relations):
        relSplit = [x.split(" ", 1) for x in relations]
        self.relations = {t:r for t, r in relSplit}
         
    def eval(self, t):
        res = None
        if not isinstance(self.relations[t], tuple):
            r = self.relations[t]
            if r.startswith("is at "):
                x, y = [int(i) for i in r.strip("is at ").split(",")]
                res = (x, y)
            elif r.startswith("is between "):
                a, b = [x.strip() for x in r.strip("is between ").split(" and ")]
                res = self.__isbetween(a, b)
            elif r.startswith("has midpoint "):
                m, b = [x.strip() for x in r.strip("has midpoint ").split(" with ")]
                res = self.__hasmidpoint(m, b)
            else:
                xy, a = [x.strip() for x in r.strip(" is ").split(" from ")]
                x, y = [int(i) for i in xy.split(",")]
                res = self.__isfrom(x, y, a)
        self.relations[t] = res
        return res

    def __isbetween(self, a, b):
        return midpoint(self.eval(a), self.eval(b))

    def __hasmidpoint(self, m, b):
        return fromMidpoint(self.eval(m), self.eval(b))

    def __isfrom(self, x, y, a):
        return add(self.eval(a), (x, y))

#Bottom-up solver
class Relations2:
    def __init__(self, relations):
        self.relations = {}
        self.relationsGraph = {}
        relSplit = [x.split(" ", 1) for x in relations]
        #Adding basic relations and bi-relations.
        for t, r in relSplit:
            if t not in self.relationsGraph:
                self.relationsGraph[t] = []
            if r.startswith("is at "):
                x, y = [int(i) for i in r.strip("is at ").split(",")]
                self.relations[t] = (x, y)
            elif r.startswith("is between "):
                m, b = [x.strip() for x in r.strip("is between ").split(" and ")]
                if m not in self.relationsGraph:
                    self.relationsGraph[m] = []
                if b not in self.relationsGraph:
                    self.relationsGraph[b] = []
                self.relationsGraph[t].append([(m, b), midpoint])
                self.relationsGraph[m].append([(t, b), fromMidpoint])
                self.relationsGraph[b].append([(t, m), fromMidpoint])
            else:
                xy, m = [x.strip() for x in r.strip(" is ").split(" from ")]
                x, y = [int(i) for i in xy.split(",")]
                if m not in self.relationsGraph:
                    self.relationsGraph[m] = []
                self.addShift(t, m, x, y)
        #If A, B, C share a midpoint and shift relations, then
        #Shift relations can be formed for all pairs.
        newlyAdded = True
        while newlyAdded:
            newlyAdded = False
            for m, rels in self.relationsGraph.items():
                for i, adjfargs in enumerate(rels):
                    a, b = None, None
                    adj, f, *args = adjfargs
                    foundRelation = False
                    if f == midpoint:
                        #The points a, b, m lie as a-m-b.
                        for i, a in enumerate(adj):
                            for req, fs, *args in self.relationsGraph[a]:
                                #Found shift a->m
                                b = adj[1-i]
                                if req == (m,):
                                    foundRelation = True
                                    x, y = args[0]
                                    self.addShift(m, b, x, y)
                                    self.addShift(a, b, 2*x, 2*y)
                                #Found shift a->b
                                if req == (b,):
                                    foundRelation = True
                                    x, y = args[0]
                                    self.addShift(a, m, x//2, y//2)
                                    self.addShift(m, b, x//2, y//2)
                                if foundRelation:
                                    break
                            if foundRelation:
                                break
                    #Remove midpoint relations
                    if foundRelation:
                        for p, treq in [[a,(b,m)], [b,(a,m)], [m,(a,b)]]:
                            for i, req_ in enumerate(self.relationsGraph[p]):
                                req, *_ = req_
                                if all((x in req for x in treq)):
                                    del self.relatrelationsGraphions[p][i]
                                    break
                            
                    
                    

    def addShift(self, a, b, x, y):
        self.relationsGraph[a].append([(b,), lambda p,q : add(p, q), (x, y)])
        self.relationsGraph[b].append([(a,), lambda p,q : add(p, q), (-x,-y)])
                
    def eval(self, t):
        prevL = -1
        solvedIter = list(self.relations.keys())
        while t not in self.relations and prevL != len(solvedIter):
            prevL = len(solvedIter)
            for s in solvedIter:
                toRemove = []
                for adj, *_ in self.relationsGraph[s]:
                    for a in (x for x in adj if x not in self.relations):
                        for i, reqfargs in enumerate(self.relationsGraph[a]):
                            req, f, *args = reqfargs
                            if all((x in self.relations for x in req)):
                                self.relations[a] = f(*[self.relations[x] for x in req], *args)
                                toRemove.append((a, i))
                                break
                for a, i in toRemove:
                    del self.relationsGraph[a][i]
            solvedIter = list(self.relations.keys())
        return self.relations[t] if t in self.relations else None

#Proper Solver
class Relations3:
    def __init__(self, relations):
        self.elems = []
        self.elemIndex = {}
        sparseMat = []
        relSplit = [x.split(" ", 1) for x in relations]
        for t, r in relSplit:
            self.__addElem(t)
            if r.startswith("is at "):
                x, y = [int(i) for i in r.strip("is at ").split(",")]
                sparseMat.append([[(t, 1)], (x, y)])
            elif r.startswith("is between "):
                a, b = [x.strip() for x in r.strip("is between ").split(" and ")]
                self.__addElem(a)
                self.__addElem(b)
                sparseMat.append([[(t, 1), (a, -0.5), (b, -0.5)], (0, 0)])
            else:
                xy, a = [x.strip() for x in r.strip(" is ").split(" from ")]
                x, y = [int(i) for i in xy.split(",")]
                self.__addElem(a)
                sparseMat.append([[(t, 1), (a, -1)], (x, y)])
        self.mat = np.zeros(shape=(len(sparseMat), len(self.elems)), dtype=np.float32)
        self.vecX = np.zeros(len(sparseMat), dtype=np.float32)
        self.vecY = np.zeros(len(sparseMat), dtype=np.float32)
        for i, row in enumerate(sparseMat):
            vals, xy = row
            self.vecX[i], self.vecY[i] = xy
            for t, val in vals:
                self.mat[i][self.elemIndex[t]] = val
        self.sols = None

    def resolve(self):
        if self.sols is None:
            solX, solY = [np.linalg.lstsq(self.mat, v)[0] for v in [self.vecX, self.vecY]]
            self.sols = [self.__toCoord(solX, solY, i) for i in range(len(self.elems))]
        return self.sols

    def eval(self, t):
        self.resolve()
        return self.sols[self.elemIndex[t]]

    
    def __addElem(self, t):
        if t not in self.elemIndex:
            self.elemIndex[t] = len(self.elems)
            self.elems.append(t)
            
    def __toCoord(self, solX, solY, i):
        try:
            return (int(solX[i]), int(solY[i]))
        except Exception():
            return (float(solX[i]), float(solY[i]))

p = InputParser("2026/D7/input.txt")
rel = Relations3(p.relations)
print(rel.eval("SHOVEL"))
print(rel.eval("X"))
#print(rel.resolve())