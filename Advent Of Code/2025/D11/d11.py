class InputParser():
    def __init__(self, file="input.txt"):
        lines = None
        with open(file) as f:
            lines = f.readlines()
        self.parse(lines)

    def parse(self, lines):
        self.graph = {line[:(i := line.index(":"))] : [out for out in line[i+1:].split()] for line in lines}

class Solver:
    def __init__(self, graph):
        self.graph = graph
        self.dp = {"out":1}
        self.dp2 = {("out", t):1 for t in [("dac", "fft"), ("fft", "dac")]} | {("out", tuple(t)):0 for t in [[], ["dac"], ["fft"]]}

    def allPossiblePaths(self, node="you"):
        if node not in self.dp:
            self.dp[node] = sum((self.allPossiblePaths(adj) for adj in self.graph[node]))
        return self.dp[node]
    
    def allProblematicPaths(self, node="svr", visited=[]):
        if node in ["dac", "fft"]:
            visited.append(node)
        cur = (node, tuple(visited))
        if cur not in self.dp2:
            self.dp2[cur] = sum((self.allProblematicPaths(adj, visited.copy()) for adj in self.graph[node]))
        return self.dp2[cur]

p = InputParser("input.txt")
#print(Solver(p.graph).allPossiblePaths())
print(Solver(p.graph).allProblematicPaths())

#1: 758 correct
#2: 490695961032000 correct