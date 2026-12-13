from parser.parser import parse
from lexer.lexer import lexer

def test_parser(code):
    try:
        tokens = lexer(code)
        ast = parse(tokens)
        print(f"Code: {code}")
        print(f"AST: {ast}\n")
    except Exception as e:
        print(f"Code: {code}")
        print(f"Error: {e}\n")

# Test simple expressions
test_parser("x = 1 + 2 * 3")
test_parser("y = [x for x in data]")
test_parser("z = (a) => a + 1")
test_parser("func(arg1, arg2)")
test_parser("l = lambda x: x * 2")
