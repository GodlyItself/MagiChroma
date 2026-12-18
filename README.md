# MagiChroma

MagiChroma is an interpreted, dynamically typed language.

>The language is still highly in development.

## WORKINGS

The language starts off by `cli.py`. It calls [`lexer\lexer.py`'s `lexer()` function](./lexer/lexer.py) to "lex" the code.
Once it returns the tokens, those tokens are fed to [`parser\parser.py`](./parser/parser.py).
The AST from that is fed to
