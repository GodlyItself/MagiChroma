from .utils_parser import (
    _state,
    TOKEN_TEXT,
    BINDING_POWER,
    peek,
    node,
    consume,
    consume_if,
    expect,
    is_identifier,
    is_number,
    number_value,
    _skip_eols,
)


def _parameter_list():
    parameters = []
    expect("LPAREN")
    _skip_eols()
    while peek() != "RPAREN":
        if not peek():
            raise SyntaxError("Unterminated parenthesized parameter list")
        name = consume()
        if not is_identifier(name):
            raise SyntaxError(f"Expected a parameter name, but found '{name}'")
        parameters.append(node("Identifier", name=name))
        _skip_eols()
        if peek() == "COMMA":
            consume()
            _skip_eols()
            continue
        if peek() != "RPAREN":
            raise SyntaxError("Expected ',' or ')' in parameter list")
    consume()
    return parameters


def _dict_key(key):
    if key["type"] == "Identifier":
        return key["name"]
    if key["type"] in ("NumericLiteral", "StringLiteral", "Literal"):
        return str(key["value"])
    return repr(key)


def _parse_slice():
    lower = None
    upper = None
    step = None

    if peek() not in ("COLON", "RBRACK"):
        lower = parse_expression()
    if consume_if("COLON"):
        if peek() not in ("COLON", "RBRACK"):
            upper = parse_expression()
        if consume_if("COLON"):
            if peek() not in ("RBRACK", ""):
                step = parse_expression()
    if lower is None and upper is None and step is None:
        return node("Slice", lower=None, upper=None, step=None)
    return node("Slice", lower=lower, upper=upper, step=step)


def parse_expression(condition=False, min_binding_power=0):
    state = _state()
    _skip_eols()
    token = peek()
    if not token:
        raise SyntaxError(f"Expected an expression at position {state['cursor']}")

    if token == "LPAREN":
        depth = 0
        arrow_index = None
        for index in range(state["cursor"], len(state["tokens"])):
            current = state["tokens"][index]
            if current == "LPAREN":
                depth += 1
            elif current == "RPAREN":
                depth -= 1
                if depth == 0:
                    following = index + 1
                    while following < len(state["tokens"]) and state["tokens"][following] == "EOL":
                        following += 1
                    if following < len(state["tokens"]) and state["tokens"][following] == "ARROW":
                        arrow_index = following
                    break

        if arrow_index is not None:
            consume()
            params = []
            _skip_eols()
            while peek() != "RPAREN":
                if not peek():
                    raise SyntaxError("Unterminated arrow-function parameter list")
                name = consume()
                if not is_identifier(name):
                    raise SyntaxError(f"Expected a parameter name, but found '{name}'")
                params.append(node("Parameter", id=node("Identifier", name=name), annotation=None))
                _skip_eols()
                if peek() == "COMMA":
                    consume()
                    _skip_eols()
                    continue
                if peek() != "RPAREN":
                    raise SyntaxError("Expected ',' or ')' in arrow-function parameters")
            consume()
            _skip_eols()
            expect("ARROW")
            _skip_eols()
            if peek() == "LBRACE":
                from .parser import parse_block
                body = parse_block()
                expression = False
            else:
                body = parse_expression()
                expression = True
            left = node(
                "ArrowFunction",
                id=node("Identifier", name=None),
                params=params,
                body=body,
                expression=expression,
            )
        else:
            consume()
            _skip_eols()
            if peek() == "RPAREN":
                consume()
                left = node("TupleExpression", elements=[], trailing_comma=False)
            else:
                left = parse_expression()
                _skip_eols()
                if peek() == "COMMA":
                    elements = [left]
                    while consume_if("COMMA"):
                        _skip_eols()
                        if peek() == "RPAREN":
                            break
                        elements.append(parse_expression())
                        _skip_eols()
                    expect("RPAREN")
                    left = node("TupleExpression", elements=elements)
                elif peek() == "RPAREN":
                    consume()
                else:
                    raise SyntaxError("Expected ')' after parenthesized expression")

    elif token == "LAMBDA":
        consume()
        args = []
        while peek() not in ("COLON", ""):
            name = consume()
            if not is_identifier(name):
                raise SyntaxError(f"Expected lambda parameter, but found '{name}'")
            args.append(node("Identifier", name=name))
            if consume_if("COMMA"):
                continue
            if peek() != "COLON":
                raise SyntaxError("Expected ',' or ':' in lambda parameters")
        expect("COLON")
        body = parse_expression()
        left = node("Lambda", args=args, body=body)

    elif token in ("NOT", "BANG", "MINUS", "PLUS", "TILDE"):
        op = consume()
        operator = "not" if op == "NOT" else TOKEN_TEXT.get(op, op)
        left = node(
            "UnaryExpression",
            operator=operator,
            argument=parse_expression(min_binding_power=70),
        )

    elif token in ("TRUE", "FALSE", "NONE"):
        value = consume()
        left = node(
            "Literal",
            value={"TRUE": True, "FALSE": False, "NONE": None}[value],
        )

    elif is_number(token):
        left = node("NumericLiteral", value=number_value(token))
        consume()

    elif token.startswith(("'", '"')):
        left = node("StringLiteral", value=token[1:-1])
        consume()

    elif is_identifier(token):
        name = consume()
        left = node("Identifier", name=name)
        if peek() == "ARROW":
            consume()
            body = parse_expression()
            left = node(
                "ArrowFunction",
                id=node("Identifier", name=None),
                params=[node("Parameter", id=left, annotation=None)],
                body=body,
                expression=True,
            )

    elif token == "LBRACK":
        consume()
        _skip_eols()
        elements = []
        comprehension = None
        if peek() == "RBRACK":
            consume()
        else:
            first = parse_expression()
            _skip_eols()
            if peek() == "FOR":
                consume()
                target = consume()
                if not is_identifier(target):
                    raise SyntaxError("Expected a comprehension target")
                expect("IN")
                iterable = parse_expression()
                comprehension = node(
                    "Comprehension",
                    element=first,
                    target=node("Identifier", name=target),
                    iterable=iterable,
                )
                if peek() == "IF":
                    consume()
                    comprehension["condition"] = parse_expression()
                _skip_eols()
                expect("RBRACK")
            else:
                elements.append(first)
                while consume_if("COMMA"):
                    _skip_eols()
                    if peek() == "RBRACK":
                        break
                    elements.append(parse_expression())
                    _skip_eols()
                expect("RBRACK")
        left = node("List", elements=elements, comp=comprehension)

    elif token == "LBRACE":
        consume()
        _skip_eols()
        if peek() == "RBRACE":
            consume()
            left = node("Dict", elements={}, comp=None)
        else:
            first = parse_expression()
            if peek() == "COLON":
                consume()
                value = parse_expression()
                elements = {}
                elements[_dict_key(first)] = value
                if peek() == "FOR":
                    consume()
                    target = consume()
                    if not is_identifier(target):
                        raise SyntaxError("Expected a comprehension target")
                    expect("IN")
                    iterable = parse_expression()
                    comprehension = node(
                        "Comprehension",
                        key=first,
                        value=value,
                        target=node("Identifier", name=target),
                        iterable=iterable,
                    )
                    if peek() == "IF":
                        consume()
                        comprehension["condition"] = parse_expression()
                    expect("RBRACE")
                    left = node("Dict", elements={}, comp=comprehension)
                else:
                    while consume_if("COMMA"):
                        _skip_eols()
                        if peek() == "RBRACE":
                            break
                        key = parse_expression()
                        expect("COLON")
                        val = parse_expression()
                        elements[_dict_key(key)] = val
                        _skip_eols()
                    expect("RBRACE")
                    left = node("Dict", elements=elements, comp=None)
            else:
                elements = [first]
                comprehension = None
                if peek() == "FOR":
                    consume()
                    target = consume()
                    if not is_identifier(target):
                        raise SyntaxError("Expected a comprehension target")
                    expect("IN")
                    iterable = parse_expression()
                    comprehension = node(
                        "Comprehension",
                        element=first,
                        target=node("Identifier", name=target),
                        iterable=iterable,
                    )
                    if peek() == "IF":
                        consume()
                        comprehension["condition"] = parse_expression()
                    expect("RBRACE")
                else:
                    while consume_if("COMMA"):
                        _skip_eols()
                        if peek() == "RBRACE":
                            break
                        elements.append(parse_expression())
                        _skip_eols()
                    expect("RBRACE")
                left = node("Set", elements=[] if comprehension else elements, comp=comprehension)

    else:
        raise SyntaxError(f"Unexpected token {token}")

    while True:
        token = peek()
        if not token:
            break

        if token == "DOT":
            bp = BINDING_POWER.get("DOT", 90)
            if bp <= min_binding_power:
                break
            consume()
            prop = consume()
            if not is_identifier(prop):
                raise SyntaxError("Expected property name after '.'")
            left = node("MemberExpression", object=left, property=node("Identifier", name=prop))
            continue

        if token == "LPAREN":
            bp = BINDING_POWER.get("LPAREN", 80)
            if bp <= min_binding_power:
                break
            consume()
            args = []
            _skip_eols()
            while peek() != "RPAREN":
                if not peek():
                    raise SyntaxError("Unterminated call argument list")
                args.append(parse_expression())
                _skip_eols()
                if peek() == "COMMA":
                    consume()
                    _skip_eols()
                    continue
                if peek() != "RPAREN":
                    raise SyntaxError("Expected ',' or ')' in call argument list")
            consume()
            left = node("CallExpression", callee=left, arguments=args)
            continue

        if token == "LBRACK":
            bp = BINDING_POWER.get("LBRACK", 90)
            if bp <= min_binding_power:
                break
            consume()
            index = _parse_slice()
            expect("RBRACK")
            left = node("IndexExpression", object=left, index=index)
            continue

        if token in ("IF",):
            bp = 5
            if bp <= min_binding_power:
                break
            consume()
            test = parse_expression(min_binding_power=5)
            expect("ELSE")
            alternate = parse_expression(min_binding_power=bp)
            left = node("ConditionalExpression", test=test, consequent=left, alternate=alternate)
            continue

        if token == "NOT" and state["tokens"][state["cursor"]:state["cursor"] + 2] == ["NOT", "IN"]:
            bp = 34
            if bp <= min_binding_power:
                break
            consume()
            consume()
            right = parse_expression(min_binding_power=bp)
            left = node("BinaryExpression", operator="not in", left=left, right=right)
            continue

        if token in ("IN", "IS"):
            bp = 34
            if bp <= min_binding_power:
                break
            op = consume()
            right = parse_expression(min_binding_power=bp)
            operator = "in" if op == "IN" else "is"
            left = node("BinaryExpression", operator=operator, left=left, right=right)
            continue

        bp = BINDING_POWER.get(token, 0)
        if bp <= min_binding_power:
            break

        op = consume()
        if token == "POWER":
            right = parse_expression(min_binding_power=bp - 1)
        else:
            right = parse_expression(min_binding_power=bp)
        left = node(
            "BinaryExpression",
            operator=TOKEN_TEXT.get(op, op),
            left=left,
            right=right,
        )

    return left
