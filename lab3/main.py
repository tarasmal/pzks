from lab2 import build_parallel_form
from lab3.commutative import generate_commutative_forms, ast_to_infix

expr = "a*(b+(c+d)/e)+b*0+5+4-1*n"

res = build_parallel_form(expr)

r = generate_commutative_forms(res.ast, max_nodes=2000)

print("Count:", len(r.trees))
print("First 10 forms:")
for s in r.forms[:10]:
    print(s)

print("Original:", ast_to_infix(res.ast))
