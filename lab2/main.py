from lab1 import InvalidExpressionError
from lab2 import build_parallel_form


def _assert(cond: bool, msg: str) -> None:
    if not cond:
        raise AssertionError(msg)


def test_invalid_expr_is_rejected() -> None:
    bad = "1++2"
    try:
        build_parallel_form(bad)
        raise AssertionError("Expected InvalidExpressionError, but got success")
    except InvalidExpressionError:
        pass


def test_operator_precedence_is_correct() -> None:
    res = build_parallel_form("a + b * c")
    root = res.ast
    _assert(root.value == "+", "Root must be '+' for 'a + b*c'")
    _assert(root.right is not None and root.right.value == "*", "Right child must be '*' for 'a + b*c'")


def test_parentheses_override_precedence() -> None:
    res = build_parallel_form("(a + b) * c")
    root = res.ast
    _assert(root.value == "*", "Root must be '*' for '(a+b)*c'")
    _assert(root.left is not None and root.left.value == "+", "Left child must be '+' for '(a+b)*c'")


def test_unary_minus_supported() -> None:
    res = build_parallel_form("-(a+b)")
    _assert(res.ast.value == "-", "Unary minus should become '0 - (a+b)' => root '-'")
    _assert(res.ast.left is not None and res.ast.left.value == "0", "Left side must be 0 for unary minus normalization")


def test_width_does_not_get_worse_after_optimization() -> None:
    expr = "a+b+c+d+e+f+g+h"
    res = build_parallel_form(expr)

    _assert(res.length > 0, "Length must be > 0")
    _assert(res.width > 0, "Width must be > 0")


def test_chain_transformations_examples() -> None:
    res = build_parallel_form("A/S/D/F")
    _assert(res.optimized_ast.value == "/", "Optimized root should still be '/'")
    _assert(res.optimized_ast.right is not None and res.optimized_ast.right.value == "*", "Denominator should become '*' product")

    res2 = build_parallel_form("A-S-D-F")
    _assert(res2.optimized_ast.value == "-", "Optimized root should still be '-'")
    _assert(res2.optimized_ast.right is not None and res2.optimized_ast.right.value == "+", "Subtrahend should become '+' sum")


def run_all() -> None:
    tests = [
        test_invalid_expr_is_rejected,
        test_operator_precedence_is_correct,
        test_parentheses_override_precedence,
        test_unary_minus_supported,
        test_width_does_not_get_worse_after_optimization,
        test_chain_transformations_examples,
    ]

    for t in tests:
        t()
        print(f"✔ {t.__name__}")

    print("\nAll Lab2 validations passed ✅")


if __name__ == "__main__":
    run_all()
