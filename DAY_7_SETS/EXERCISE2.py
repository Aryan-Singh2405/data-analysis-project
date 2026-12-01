A = {19, 22, 24, 20, 25, 26}
B = {19, 22, 20, 25, 26, 24, 28, 27}
ST = A.union(B)
print(ST)
ST2 = A.intersection(B)
print(ST2)
print(A.issubset(B))
print(A.isdisjoint(B))
print(A.union(B))
print(B.union(A))
del A
del B
