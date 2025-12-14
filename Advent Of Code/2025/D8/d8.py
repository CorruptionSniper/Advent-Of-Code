import heapq
from math import prod

class InputParser():
    def __init__(self, file="input.txt"):
        lines = None
        with open(file) as f:
            lines = f.readlines()
        self.parse(lines)

    def parse(self, lines):
        self.boxCoords = [tuple((int(x) for x in line.split(','))) for line in lines]

def connectK(boxCoords, k):
    connections = [[] for _ in range(len(boxCoords))]
    minDistsHeap = [(1 << 62, -1, -1) for _ in range(k)]
    heapq.heapify(minDistsHeap)
    for i, coord in enumerate(boxCoords):
        for j, coord2 in enumerate(boxCoords[i+1:],i+1):
            heapq.heappushpop_max(minDistsHeap, (dist(coord, coord2), i, j))
    for _, i, j in minDistsHeap:
        connections[i].append(j)
        connections[j].append(i)
    return connections

def largestCircuitProduct(connections, n):
    visited = [False]*len(connections)
    circuitSizes = []
    for node in range(len(connections)):
        if not visited[node]:
            visited[node] = True
            circuitSize = 1
            stack = [node]
            while stack:
                curNode = stack[-1]
                stack.pop()
                for adjNode in connections[curNode]:
                    if not visited[adjNode]:
                        visited[adjNode] = True
                        circuitSize += 1
                        stack.append(adjNode)
            circuitSizes.append(circuitSize)
    return prod(sorted(circuitSizes, reverse=True)[:n])

def circuitProduct(boxCoords):
    minDistsHeap = []
    heapq.heapify(minDistsHeap)
    for i, coord in enumerate(boxCoords):
        for j, coord2 in enumerate(boxCoords[i+1:],i+1):
            heapq.heappush(minDistsHeap, (dist(coord, coord2), i, j))
    visited = [False]*len(boxCoords)
    circuits = []
    for _, i, j in heapq.nsmallest(len(minDistsHeap), minDistsHeap):
        if not visited[i] and not visited[j]:
            circuits.append(set([i, j]))
        cJ = None
        if visited[j]:
            for cJ, circuit in enumerate(circuits):
                if j in circuit:
                    break
        cI = None
        if visited[i]:
            for cI, circuit in enumerate(circuits):
                if i in circuit:
                    break
            circuits[cI] |= (cJ is not None and circuits[cJ]) or set([j])
            if cJ is not None and cJ != cI:
                del circuits[cJ]
        elif visited[j]:
            circuits[cJ].add(i)
        visited[i] = True
        visited[j] = True
        if len(circuits[0]) == len(boxCoords):
            return boxCoords[i][0]*boxCoords[j][0]

def dist(p1, p2):
    return sum((x*x for x in (c1 - c2 for c1, c2 in zip(p1, p2))))

p = InputParser("input.txt")
#print(largestCircuitProduct(connectK(p.boxCoords, 1000), 3))
print(circuitProduct(p.boxCoords))

#1: 83520 correct
#2: 1131823407 correct