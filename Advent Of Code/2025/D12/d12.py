DIM, PRESENT_COUNTS = 0, 1
X, Y = 0, 1
SPACE, BLOCK = ".", "#"

class InputParser():
    def __init__(self, file="input.txt"):
        lines = None
        with open(file) as f:
            lines = f.readlines()
        self.parse(lines)

    def parse(self, lines):
        presentCount = 6
        self.presents = [[line.strip('\n') for line in lines[i+1:i+4]] for i in range(0, 5*presentCount, 5)]
        self.queries = [(tuple((int(x) for x in line[:s].split("x"))),
                         tuple((int(x) for x in line[s+2:].split()))) 
                        for line in lines[5*presentCount:] 
                        if (s := line.index(":"))]

def flip(present):
    s = []
    for y in range(len(present)):
        s.append([])
        for x in range(len(present[0])):
            s[-1].append(present[x][y])
    return ["".join(row) for row in s]

def rotate(present):
    s = []
    for y in range(len(present)):
        s.append([])
        for x in range(len(present[0])):
            s[-1].append(present[x][-(y+1)])
    return ["".join(row) for row in s]

def blockCount(present):
    return sum((row.count(BLOCK) for row in present))

def pruneTrivialWorksQueries(queries):
    prunedQueries = [query for query in queries if (query[DIM][X]//3)*(query[DIM][Y]//3) < sum(query[PRESENT_COUNTS])]
    return (len(queries) - len(prunedQueries), prunedQueries)

def pruneTrivialNotWorksQueries(queries, presentBlockCount):
    aSPQ = [(aS, query) for query in queries 
            if (aS := sum((count*nBlocks for count, nBlocks in zip(query[PRESENT_COUNTS], presentBlockCount))) - query[DIM][X]*query[DIM][Y]) >= 0]
    availableSpaces, prunedQueries = (list(map(lambda x:x[0], aSPQ)), list(map(lambda x:x[1], aSPQ)))
    return (availableSpaces, prunedQueries)



def greedyFill(query, presents):
    dim, presentCount = query
    x, y = dim
    

def possibleCount(queries, presents):
    total = 0
    presentBlockCount = list(map(blockCount, presents))
    c, queries2 = pruneTrivialWorksQueries(queries)
    total += c
    aS, queries3 = pruneTrivialNotWorksQueries(queries2, presentBlockCount)
    print(*queries3, sep='\n')
    return total

p = InputParser("input.txt")
print(possibleCount(p.queries, p.presents))
#Queries: 1000
#TotalPrune: 401
#Remaining: 599

#1: 599 correct