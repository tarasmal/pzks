from lab1 import validate_expression
from lab2 import build_parallel_form
from lab2.graphviz_export import render_ast

expr = "a*(b+(c+d)/e)+b*0+5+4-1*n"
print(validate_expression(expr))
res = build_parallel_form(expr)

files1 = render_ast(res.ast, out_dir="out", name="raw_ast", fmt="png")
files2 = render_ast(res.optimized_ast, out_dir="out", name="optimized_ast", fmt="png")

print("RAW:", files1.out_path)
print("OPT:", files2.out_path)

