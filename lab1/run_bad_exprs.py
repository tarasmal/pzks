from lab1 import ensure_valid_expression, InvalidExpressionError

expressions = [
    "-3+12*c*d/e-d*f2/cd*(a+2.2*4)",
    "-(b+c)+func1*((1*a*baa+1*bj_ko2*(j-e)))",
    "-a+b2*0-nm",
    "g2*(((b-17.3)))+((6-cos(5)))",
    "-(215.01+312.2)*b+(1+c)",
]


for expr in expressions:
    print("\nExpression:", expr)
    try:
        ensure_valid_expression(expr)
        print("No errors")
    except InvalidExpressionError as e:
        print(e)
