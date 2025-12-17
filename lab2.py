from lab1 import ensure_valid_expression, InvalidExpressionError

try:
    tokens = ensure_valid_expression("a+b*c(c-2)")
    print(tokens)
except InvalidExpressionError as e:
    for err in e.errors:
        print(err)
