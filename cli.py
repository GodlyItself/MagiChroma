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
        print(bytecode(input_stream))
        print(empty)
        execute([Opcodes.LOAD_CONST, 0, 1, 0, Opcodes.STORE_VAR, 0, 0, 0, Opcodes.LOAD_VAR, 1, 0, 0, Opcodes.PRINT, 1, 0, 0])
    except KeyboardInterrupt:
        print("Program Stopped Successfully.")
        console.print_exception(extra_lines=3, show_locals=True)