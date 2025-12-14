class InputParser():
    def __init__(self, file="input.txt"):
        lines = None
        with open(file) as f:
            lines = f.readlines()
        self.parse(lines)

    def parse(self, lines):
        self.start = lines[0].index('S')
        self.splitterRows = [set([i for i, c in enumerate(line) if c == '^']) for line in lines[2::2]]

class Solver:
    def __init__(self, splitterRows):
        self.splitterRows = splitterRows
        self.dp = {}

    def getTachnyonFoldSplits(self, start):
        totalSplits = 0
        beams = [start]
        for splitterRow in self.splitterRows:
            newBeams = []
            for beamI in beams:
                if beamI in splitterRow:
                    totalSplits += 1
                    if not len(newBeams) or newBeams[-1] != beamI - 1:
                        newBeams.append(beamI - 1)
                    newBeams.append(beamI + 1)
                elif not len(newBeams) or newBeams[-1] != beamI:
                    newBeams.append(beamI)
            beams = newBeams
        return totalSplits

    def getQuantTachnyonFoldTimelines(self, x, y=0):
        if y == len(self.splitterRows):
            return 1
        coords = (x, y)
        if coords not in self.dp:
            offsets = [-1, 1] if x in self.splitterRows[y] else [0]
            self.dp[coords] = sum((self.getQuantTachnyonFoldTimelines(x+i, y+1) for i in offsets))
        return self.dp[coords]

p = InputParser("input.txt")
s = Solver(p.splitterRows)
print(s.getTachnyonFoldSplits(p.start))
print(s.getQuantTachnyonFoldTimelines(p.start))

#1: 1550 correct
#2: 9897897326778 correct