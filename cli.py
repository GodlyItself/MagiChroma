from rich.console import Console
from rich.traceback import install

import lexer
import parser
from bytecode.bytecode import Opcodes, bytecode
from executor.engine import execute
from pretty_print import pretty_print as pprint


def AST(code):
    return parser.parse(lexer.lexer(code))

test_arithmetic = [
    Opcodes.LOAD_CONST, 0, 100, 0,
    Opcodes.LOAD_CONST, 1, 10, 0,
    Opcodes.ADD, 2, 0, 1,
    Opcodes.PRINT_VALUE, 2, 0, 0,
]

if __name__ == "__main__":
    try:
        console = Console()
        logo = """
        ███╗   ███╗  █████╗   ██████╗  ██╗  ██████╗ ██╗  ██╗ ██████╗   ██████╗  ███╗   ███╗  █████╗
        ████╗ ████║ ██╔══██╗ ██╔════╝  ██║ ██╔════╝ ██║  ██║ ██╔══██╗ ██╔═══██╗ ████╗ ████║ ██╔══██╗
        ██╔████╔██║ ███████║ ██║  ███╗ ██║ ██║      ███████║ ██████╔╝ ██║   ██║ ██╔████╔██║ ███████║
        ██║╚██╔╝██║ ██╔══██║ ██║   ██║ ██║ ██║      ██╔══██║ ██╔══██╗ ██║   ██║ ██║╚██╔╝██║ ██╔══██║
        ██║ ╚═╝ ██║ ██║  ██║ ╚██████╔╝ ██║ ╚██████╗ ██║  ██║ ██║  ██║ ╚██████╔╝ ██║ ╚═╝ ██║ ██║  ██║
        ╚═╝     ╚═╝ ╚═╝  ╚═╝  ╚═════╝  ╚═╝  ╚═════╝ ╚═╝  ╚═╝ ╚═╝  ╚═╝  ╚═════╝  ╚═╝     ╚═╝ ╚═╝  ╚═╝
        """
        print(logo)
        install(show_locals=True)

        empty = "\n" * 3

        input_stream =\
    """ let x = 0; let y = 1; x = 2"""
        # print(lexer.lexer(input_stream))
        # pprint(parser.parse(lexer.lexer(input_stream)))
        compiled = bytecode(input_stream)
        print(compiled)
        print(empty)
        execute(compiled)
    except KeyboardInterrupt:
        print("Program Stopped Successfully.")
        console.print_exception(extra_lines=3, show_locals=True)