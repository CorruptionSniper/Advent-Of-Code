from math import isinf

INF = float('inf')

def binarySearch(arr, t):
    lb = 0
    ub = len(arr)
    while lb < ub:
        m = (lb + ub) >> 1
        val = arr[m]
        if val < t:
            lb = m + 1
        else:
            ub = m
    return lb

class Inequality:
    def __init__(self, *args):
        self.ineq = []
        for l, r in args:
            self.add(l, r)

    #Adds the interval [l,r) to the inequality.
    def add(self, l, r):
        if l < r:
            li, ri = binarySearch(self.ineq, l), binarySearch(self.ineq, r)
            self.ineq[li:ri] = [l]*(not li & 1 or li in [0, len(self.ineq)]) + [r]*(not ri & 1 or ri in [0, len(self.ineq)])

    def union(self, other):
        for l, r in other:
            self.add(l, r)

    def complement(self):
        if not self.ineq:
            self.ineq = [-INF, INF]
            return
        if isinf(self.ineq[0]):
            del self.ineq[0]
        else:
            self.ineq = [-INF] + self.ineq
        if isinf(self.ineq[-1]):
            del self.ineq[-1]
        else:
            self.ineq.append(INF)

    def intersection(self, other):
        other.complement()
        self.complement()
        self.union(other)
        self.complement()

        other.complement()

    def setminus(self, other):
        self.complement()
        self.union(other)
        self.complement()

    def __iter__(self):
        return (self.ineq[i:i+2] for i in range(0, len(self.ineq), 2))

    def __list__(self):
        return [x for x in self]

    def __repr__(self):
        return "{" + ", ".join([f"[{l},{r})" for l, r in self]) + "}"

if __name__ == "__main__":
    q1 = Inequality((0, 10), (-100, -90), (5, 12), (-10, 40), (100, 120))
    print(q1)
    q2 = Inequality((50, 150))
    q1.union(q2)
    print(q1)
    q1.complement()
    print(q1)
    q1.complement()
    print(q1)
    q3 = Inequality((-200, 0))
    q1.intersection(q3)
    print(q1)
    q4 = Inequality((-5, -3))
    q1.setminus(q4)
    print(q1)