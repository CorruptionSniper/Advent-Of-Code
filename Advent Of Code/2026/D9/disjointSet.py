class DisjointSet:
    def __init__(self, n):
        self.rep = [i for i in range(n)]
        self.n = n
        self.unique = n

    def same(self, x, y):
        return self.repOf(x) == self.repOf(y)

    def union(self, x, y):
        repX, repY = self.repOf(x), self.repOf(y)
        if repX != repY:
            rep = min(repX, repY)
            self.rep[repX] = self.rep[repY] = self.rep[x] = self.rep[y] = rep
            self.unique -= 1
            return rep
        return repX

    def repOf(self, x):
        repX = self.rep[x]
        while repX != (t := self.rep[repX]):
            repX = t
        self.rep[x] = repX
        return repX

    def toList(self):
        l = {}
        for i, r in enumerate((self.repOf(x) for x in range(self.n))):
            if r not in l:
                l[r] = [i]
            else:
                l[r].append(i)
        return list(l.values())

    def __repr__(self):
        return str(self.toList())

if __name__ == "__main__":
    d = DisjointSet(5)
    d.union(0, 4)
    d.union(1, 3)
    print(d)
    d.union(2, 3)
    print(d)
    d.union(4, 3)
    print(d)