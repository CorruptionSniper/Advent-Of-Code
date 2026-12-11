S = "roygbv"
MAP = {c:i for i, c in enumerate(S)}

class InputParser():
    def __init__(self, file="input.txt"):
        lines = None
        with open(file) as f:
            lines = f.readlines()
        self.parse(lines)
        
    def parse(self, lines):
        self.barcodes = [s.strip("\n") for s in lines]
        self.barcode = "".join(self.barcodes)

def fillBarcode(code):
    m = [0 if c == "?" else 1 << MAP[c] for c in code]
    for l in range(1, len(code)):
        f = [0]*l
        noConflicts = True
        for i, c in enumerate(m):
            if c == 0 or f[i % l] & ~c == 0:
                f[i % l] |= c
            else:
                noConflicts = False
                break
        if noConflicts:
            return l
    return len(code)

p = InputParser("2026/D4/input.txt")
print(sum(fillBarcode(code) for code in p.barcodes))
print(fillBarcode(p.barcode))