import ast
from contextvars import ContextVar

from lexer.token_list import tokens


def number_value(string):
    value = ast.literal_eval(string)
    if type(value) not in (int, float, complex):
        raise ValueError(f"Not a numeric literal: {string}")
    return value


def is_number(string):
    try:
        number_value(string)
        return True
    except (SyntaxError, ValueError, TypeError):
        return False


TOKEN_TEXT = {token_type: text for text, token_type in tokens.items()}
BINDING_POWER = {
    "OR_OR": 10,
    "PIPE": 11,
    "OR": 10,
    "AND_AND": 20,
    "AND": 20,
    "AMPERSAND": 25,
    "CARET": 26,
    "SHIFT_LEFT": 30,
    "SHIFT_RIGHT": 30,
    "LESS_THAN": 35,
    "GREATER_THAN": 35,
    "LESS_EQUAL": 35,
    "GREATER_EQUAL": 35,
    "EQUAL": 35,
    "NOT_EQUAL": 35,
    "STRICT_EQUAL": 35,
    "STRICT_NOT_EQUAL": 35,
    "PLUS": 40,
    "MINUS": 40,
    "MULTIPLY": 50,
    "DIVIDE": 50,
    "INTEGER_DIVIDE": 50,
    "MODULO": 50,
    "POWER": 60,
    "LPAREN": 80,
}

_parser_state = ContextVar("parser_state", default=None) 


def _state():
    state = _parser_state.get()
    if state is None:
        raise RuntimeError("Parser state is not initialized")
    return state


def node(node_type, **fields):
    return {"type": node_type, **fields}


def peek():
    state = _state()
    if state["cursor"] < len(state["tokens"]):
        return state["tokens"][state["cursor"]]
    return ""


def consume():
    state = _state()
    token = peek()
    if token:
        state["cursor"] += 1
    return token

def consume_if(token_type):
    if peek() == token_type:
        consume()
        return True
    return False

def expect(expected_type):
    token = peek()
    if token != expected_type:
        raise SyntaxError(
            f"Expected '{expected_type}', but found '{token}' "
            f"at position {_state()['cursor']}"
        )
    return consume()

def is_identifier(token):
    return (
        token.isidentifier()
        and token not in tokens
        and token not in tokens.values()
    )

def _skip_eols():
    while consume_if("EOL"):
        pass
