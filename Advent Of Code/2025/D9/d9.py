X, Y = 0, 1

class InputParser():
    def __init__(self, file="input.txt"):
        lines = None
        with open(file) as f:
            lines = f.readlines()
        self.parse(lines)

    def parse(self, lines):
        self.cornerCoords = [tuple((int(x) for x in line.split(','))) for line in lines]

def largestRectangle(cornerCoords):
    return max(largestRectangleOriented(cornerCoords),
               largestRectangleOriented([(-y, x) for x, y in p.cornerCoords]))

def largestRectangleOriented(cornerCoords):
    cornerCoords = sorted(cornerCoords)
    maxBry = -(1 << 30)
    brCornerCoords = [(brx, bry) for brx, bry in reversed(cornerCoords) if (bry > maxBry) and ((maxBry := bry) or True)]
    maxArea = 0
    minTly = 1 << 30
    for tlx, tly in cornerCoords:
        if tly >= minTly:
            continue
        minTly = tly
        for brx, bry in brCornerCoords:
            maxArea = max(maxArea, (bry - tly + 1)*(brx - tlx + 1))
    return maxArea

def regionLargestRectangle(cornerCoords):
    vertEdges = sorted([(s[X], tuple(sorted([s[Y], e[Y]]))) for s, e in zip(cornerCoords, cornerCoords[1:] + [cornerCoords[0]]) if s[X] == e[X]])
    horEdges = sorted([(s[Y], tuple(sorted([s[X], e[X]]))) for s, e in zip(cornerCoords, cornerCoords[1:] + [cornerCoords[0]]) if s[Y] == e[Y]])
    maxArea = 0
    for i, tlc1 in enumerate(cornerCoords):
        for tlc2 in cornerCoords[i+1:]:
            lx, rx = sorted([tlc1[X], tlc2[X]])
            ty, by = sorted([tlc1[Y], tlc2[Y]])
            lVertI, rVertI = [binarySearch((x, ), vertEdges) for x in [lx, rx]]
            tHorI, bHorI = [binarySearch((y, ), horEdges) for y in [ty, by]]
            if      all(((not (lx < x < rx)) or (cY[1] <= ty or by <= cY[0]) for x, cY in vertEdges[lVertI+1:rVertI+1])
              ) and all(((not (ty < y < by)) or (cX[1] <= lx or rx <= cX[0]) for y, cX in horEdges[tHorI+1:bHorI+1])):
                maxArea = max(maxArea, (rx - lx + 1)*(by - ty + 1))
                if maxArea == 30:
                    print(tlc1, tlc2)
    return maxArea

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

p = InputParser("input.txt")
#print(largestRectangle(p.cornerCoords))
print(regionLargestRectangle(p.cornerCoords))

#1: 4776100539 correct
#2: 1467575648 too low
#   1476550548 correct
