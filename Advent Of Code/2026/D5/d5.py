MAX = 9999

class InputParser():
    def __init__(self, file="input.txt"):
        lines = None
        with open(file) as f:
            lines = f.readlines()
        self.parse(lines)
        
    def parse(self, lines):
        self.instructions = [x.strip("[]") for x in lines[0].strip('\n').split()]

def toOct(n):
    n0 = n + 0
    pn = 1
    pm = 1
    while pn <= n:
        pn *= 8
        pm *= 10
    pn //= 8
    pm //= 10
    m = 0
    while pn > 0:
        q, n = divmod(n, pn)
        m += q*pm
        pn //= 8
        pm //= 10
    return m

def bksp(n):
    return int(str(n)[:-1] or "0")

def repr(n, a, b):
    return int(str(n).replace(a, b))

def app(n, a):
    return int(str(n) + a)

def toFunc(ins):
    if ins == "oct":
        return toOct
    if ins == "bksp":
        return bksp
    if ins[0] == "*":
        return lambda x : x * int(ins[1])
    if ins[0] == "/":
        return lambda x : x // int(ins[1])
    if ins[1:3] == "->":
        return lambda x : repr(x, ins[0], ins[3])
    return lambda x : app(x, ins[0])

def apply(f, arr):
    return (fx for x in arr if (fx := f(x)) <= MAX)

def findAllReachable(funcs, k=MAX):
    r = set([0])
    ri = set([0])
    for _ in range(k):
        rni = set([])
        for f in funcs:
            rni |= set(apply(f, ri))
        rni -= r
        if not rni:
            break
        r |= rni
        ri = rni
    return list(r)

p = InputParser("2026/D5/input.txt")
funcs = [toFunc(ins) for ins in p.instructions]
l3 = sorted(findAllReachable(funcs, 3))
print(l3)
print(sum(l3))
l = findAllReachable(funcs)
print(sum(l))