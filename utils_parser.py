from contextvars import ContextVar

from token_list import tokens

def is_number(string):
    try:
        complex(string)
        return True
    except (ValueError, TypeError):
        return False
TOKEN_TEXT = {token_type: text for text, token_type in tokens.items()}
BINDING_POWER = {
    "OR": 10,
    "OR_OR": 10,
    "AND": 20,
    "AND_AND": 20,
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