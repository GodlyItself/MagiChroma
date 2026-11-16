from rich.traceback import install
from rich.console import Console
from rich.syntax import Syntax


import lexer
import parser
from pretty_print import pretty_print as pprint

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

    input_stream =\
        """let x = 1; x = 2"""
    print(lexer.lexer(input_stream))
    pprint(parser.parse(lexer.lexer(input_stream)))
except KeyboardInterrupt:
    print("Program Stopped Successfully.")
    console.print_exception(extra_lines=3, show_locals=True)