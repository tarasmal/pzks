from lab2 import build_parallel_form
from lab4.associative import generate_associative_forms, ast_to_infix

expr = "a*(b+(c+d)/e)+b*0+5+4-1*n"

res = build_parallel_form(expr)

r4 = generate_associative_forms(res.ast, max_nodes=2000)

print("count:", len(r4.trees))
print("Original:", ast_to_infix(res.ast))
print("First 10 associative forms:")
for s in r4.forms[:10]:
    print(s)
