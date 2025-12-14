class InputParser():
    def __init__(self, file="input.txt"):
        lines = None
        with open(file) as f:
            lines = f.readlines()
        self.parse(lines)
        
    def parse(self, lines):
        e = lines.index('\n')
        self.ranges = [tuple((int(x) for x in line.strip('\n').split('-'))) for line in lines[:e]]
        self.products = [int(x) for x in lines[e+1:]]


class Range:
    def __init__(self, *ranges):
        self.ranges = list((-(1 << 62), 1 << 62))
        for range in ranges:
            self.add(*list(range))

    def add(self, s, e):
        sI = binarySearch(s, self.ranges)
        eI = binarySearch(e, self.ranges)
        sI += 1*(self.ranges[sI] != s)
        self.ranges[sI:eI+1] = [s]*(sI & 1 == 1) + [e]*(eI & 1 == 0)

    def __contains__(self, t):
        tI = binarySearch(t, self.ranges)
        return (tI & 1 == 1) or (self.ranges[tI] == t)

    def __len__(self):
        return sum((e - s + 1 for s, e in zip(self.ranges[1:-1:2],self.ranges[2:-1:2])))
    
    def __repr__(self):
        return str(self.ranges[1:-1])
    
    def __str__(self):
        return self.__repr__()
    

def binarySearch(t, arr):
    lb, ub = 0, len(arr) - 1
    while lb <= ub:
        mid = (lb + ub) >> 1
        if arr[mid] == t:
            return mid
        elif arr[mid] < t:
            lb = mid + 1
        else:
            ub = mid - 1
    return max(ub, 0)

def freshProductsCount(ranges, products):
    valid = Range(*ranges)
    return sum((1 for product in products if product in valid))

def freshProductRangeSize(ranges):
    return len(Range(*ranges))

parser = InputParser("input.txt")
#print(freshProductsCount(parser.ranges, parser.products))
print(freshProductRangeSize(parser.ranges))
#1: 1000 too high
#   726 correct

#2: 354226555270043 correct