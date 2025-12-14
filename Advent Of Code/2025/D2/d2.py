from math import log10, floor

class InputParser():
    def __init__(self, file="input.txt"):
        lines = None
        with open(file) as f:
            lines = f.readlines()
        self.parse(lines)
        
    def parse(self, lines):
        self.productIDs = [tuple([int(x) for x in line.split('-')]) for line in lines[0].split(',')]

def invalidIDSumBforce(ranges):
    dupes = generateDupes(99999)
    total = 0
    for s, e in ranges:
        total += sum(dupe for dupe in dupes if s <= dupe <= e)
    return total

def invalidIDSumBSearch(ranges):
    maxN = max((e for s, e in ranges))
    dupes = [0] + generateDupes2(maxN)
    cumSum = [0]*len(dupes)
    for i, dupe, in enumerate(dupes[1:], 1):
        cumSum[i] += cumSum[i-1] + dupe
    total = 0
    for s, e in ranges:
        total += cumSum[binarySearch(e, dupes)] - (cumSum[binarySearch(s-1, dupes)])
    return total

def generateDupes(n):
    return [int(str(x)*2) for x in range(1, n)]

def invalidIDSumBSearch2(ranges):
    maxN = max((e for s, e in ranges))
    dupes = [0] + generateDupes2(maxN)
    cumSum = [0]*len(dupes)
    for i, dupe, in enumerate(dupes[1:], 1):
        cumSum[i] += cumSum[i-1] + dupe
    total = 0
    for s, e in ranges:
        total += cumSum[binarySearch(e, dupes)] - (cumSum[binarySearch(s-1, dupes)])
    return total

def generateDupes2(maxN):
    dupes = []
    contSignal = False
    for n in range(1, 10*10**(len(str(maxN)) >> 1) - 1):
        strN = str(n)
        for repeatLength in range(2, 99999):
            if (toApp := int(strN*repeatLength)) <= maxN:
                dupes.append(toApp)
            else:
                contSignal = True
                break
        if contSignal:
            contSignal = False
            continue
    return sorted(list(set(dupes)))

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

#print(invalidIDSumBforce(InputParser("input.txt").productIDs))
print(invalidIDSumBSearch2(InputParser("input.txt").productIDs))

#maxRange = 200,000
#maxValue = 10,000,000,000
#totalNumbersToCheck = 1,500,000

#1:
#3374371679 too low
#9576919598 too low
#19574776074 correct

#2: 25912654282 correct