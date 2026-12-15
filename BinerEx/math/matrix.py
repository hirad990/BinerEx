"""matrix mathematics tools."""
def transpose(matrix): return [list(row) for row in zip(*matrix)]
def multiply(a,b):
    if not a or not b or len(a[0])!=len(b): raise ValueError("incompatible dimensions")
    if any(len(row)!=len(a[0]) for row in a) or any(len(row)!=len(b[0]) for row in b): raise ValueError("matrices must be rectangular")
    bt=transpose(b)
    return [[sum(x*y for x,y in zip(row,col)) for col in bt] for row in a]
def identity(size):
    if size<0: raise ValueError("size must be non-negative")
    return [[1 if i==j else 0 for j in range(size)] for i in range(size)]
def determinant(matrix):
    if not matrix or any(len(row)!=len(matrix) for row in matrix): raise ValueError("matrix must be square")
    if len(matrix)==1: return matrix[0][0]
    return sum((-1)**j*matrix[0][j]*determinant([row[:j]+row[j+1:] for row in matrix[1:]]) for j in range(len(matrix)))
