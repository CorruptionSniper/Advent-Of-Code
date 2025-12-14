class InputParser():
    def __init__(self, file="input.txt"):
        lines = None
        with open(file) as f:
            lines = f.readlines()
        self.parse(lines)
        
    def parse(self, lines):
        self.rotations = [(-1 if line[0] == 'L' else 1)*int(line[1:]) for line in lines]
    
def getPassword1(rotations):
    start = 50
    password = 0
    for r in rotations:
        start += r
        start %= 100
        password += 1*(start == 0)
    return password

lines = []

def getPassword2(rotations):
    start = 50
    password = 0
    prev = None
    for r in rotations:
        signR = 1 if r > 0 else -1
        rots, r = divmod(abs(r), 100)
        start += r*signR
        password += rots
        inc = None
        if r != 0 and prev != 0:
            inc = 1*(start == 0 or start != (start := start % 100))
            password += inc
        else:
            start %= 100
        prev = start
        print(rots, inc, start)
    return password

print(getPassword2(InputParser("input.txt").rotations))

#6067 too low
#6095 too low