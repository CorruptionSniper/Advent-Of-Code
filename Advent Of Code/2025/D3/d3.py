class InputParser():
    def __init__(self, file="input.txt"):
        lines = None
        with open(file) as f:
            lines = f.readlines()
        self.parse(lines)
        
    def parse(self, lines):
        self.banks = [line.strip('\n') for line in lines]

def maxJoltage(banks):
    total = 0
    for bank in banks:
        d1, d2 = "0", "0"
        for i, char in enumerate(bank[:-1]):
            if d1 < char:
                d1 = char
                d2 = bank[i + 1]
            else:
                d2 = max(d2, char)
        d2 = max(d2, bank[-1])
        total += int(d1 + d2)
    return total

def maxJoltage2(banks):
    n = 12
    total = 0
    for bank in banks:
        digits = []
        lb = 0
        for i in range(n):
            d, lb = max(((c, j) for j, c in enumerate(bank[lb:-(n-i-1) or None], lb)), key=lambda x:x[0])
            digits.append(d)
            lb += 1
        total += int("".join(digits))
    return total

print(maxJoltage2(InputParser("input.txt").banks))

#1: 17428 too low
#   17430 correct

#2: 10903393069928 too low
#   11999982315517
#   171975854269367

#3121910778619
#