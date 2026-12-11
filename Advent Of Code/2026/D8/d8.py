from math import sqrt, floor


class InputParser():
    def __init__(self, file="input.txt"):
        lines = None
        with open(file) as f:
            lines = f.readlines()
        self.parse(lines)
        
    def parse(self, lines):
        self.seed, s, l = [line.strip("\n").split(":")[1].strip(" ") for line in lines]
        self.pwdStart, self.pwdLength = int(s), int(l)

"""For a strictly increasing `f`, finds `x` in `[lb, ub)` s.t. `f(x) = y`.
    O(f)*O(log(ub-lb)) time and O(1) space."""
def fSearch(y, f, lb, ub):
    while lb < ub:
        m = (lb + ub) >> 1
        fm = f(m)
        if fm == y:
            return m
        elif fm < y:
            lb = m+1
        else:
            ub = m
    return None

class PWDGen:
    def __init__(self, seed):
        self.seed = seed
        self.l = len(self.seed)

    """Given `x` in `[n-1, 2(n-1)]`, returns the position `x` will 
        be copied to after the `n`th iteration
        O(1) time, O(1) space."""
    def f(self, x, n):
        return self.l + n*(n-1)//2 + (2*(n-1) - x)

    """Gives the `n`th iteration which generated the associated `x`.
        `O(1)` time, `O(1)` space."""
    def iterOf(self, x):
        return int(floor(0.5 + sqrt(1 + 8*(x - self.l))/2))

    """Returns the `x` in `[n-1, 2(n-1)]`, which is copied to `y`.
    O(log(n)) time, O(1) space."""
    def fInv(self, y):
        n = self.iterOf(y)
        x = fSearch(-y, lambda x : -self.f(x, n), n-1, 2*n - 1)
        return x

    """Returns the element `x` in `[0, l)`, such that `f^k(x) = y` for some natural `k`.
    O(log(n)) time, O(1) space."""
    def origin(self, y):
        while y >= self.l:
            y = self.fInv(y)
        return y

    """Returns the `k`th character of the string."""
    def char(self, k):
        return self.seed[self.origin(k-1)]

    """Returns the string generated on `[s, s+l)`."""
    def get(self, s, l):
        return "".join([self.char(x) for x in range(s, s+l)])

p = InputParser("2026/D8/input.txt")
print(p.seed, p.pwdStart, p.pwdLength)
g = PWDGen(p.seed)
#print("".join([str(g.origin(x)) for x in range(5, 20)]))
print(g.get(p.pwdStart, p.pwdLength))
print(g.get(100000000000000+p.pwdStart, p.pwdLength))