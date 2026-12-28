from sys import argv

from rich.console import Console
from rich.traceback import install

import lexer
import parser
from bytecode.bytecode import Opcodes, bytecode
from executor.engine import execute
from pretty_print import pretty_print as pprint


def AST(code):
    return parser.parse(lexer.lexer(code))


if __name__ == "__main__":
    try:
        arguments = argv[1:]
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
    """ let x = 1; x = 1+ 2"""

        if "-l" in arguments:
            print(lexer.lexer(input_stream))

        if "-p" in arguments:
            pprint(parser.parse(lexer.lexer(input_stream)))

        compiled = bytecode(input_stream)

        if "-b" in arguments:
            print(compiled)

        print(empty)
        execute(compiled)

    except KeyboardInterrupt:
        print("Program Stopped Successfully.")
        console.print_exception(extra_lines=3, show_locals=True)