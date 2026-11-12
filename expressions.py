from utils_parser import _state, TOKEN_TEXT, BINDING_POWER, _parser_state, peek, node, consume, expect, consume_if, is_identifier

def parse_expression(min_bp=0, condition=False):
    token = consume()

    if token is None:
        raise SyntaxError(
            f"Expected an expression at position {_state()['cursor']}"
        )

    # --------------------------------------------------
    # PREFIX EXPRESSIONS
    # --------------------------------------------------

    if token in ("NOT", "PLUS", "MINUS", "BIT_NOT"):
        operator = {
            "NOT": "not",
            "PLUS": "+",
            "MINUS": "-",
            "BIT_NOT": "~",
        }[token]

        # Python: not has lower precedence than arithmetic.
        # Unary +/-/~ bind more tightly.
        argument = parse_expression(
            40 if token == "NOT" else 110
        )

        left = node(
            "UnaryExpression",
            operator=operator,
            argument=argument,
        )

    # Parenthesized expressions, tuples and arrow functions
    elif token == "LPAREN":
        if peek() == "RPAREN":
            consume()
            left = node("TupleExpression", elements=[])

        else:
            elements = [parse_expression()]

            while peek() == "COMMA":
                consume()

                if peek() == "RPAREN":
                    break

                elements.append(parse_expression())

            expect("RPAREN")

            if len(elements) == 1:
                left = elements[0]
            else:
                left = node(
                    "TupleExpression",
                    elements=elements,
                )

        # (x, y) => expression
        if peek() == "ARROW":
            consume()

            # Implement this helper to extract and validate
            # Identifier nodes from the expression/tuple.
            parameters = expression_to_parameters(left)

            body = parse_expression(5)

            left = node(
                "ArrowFunctionExpression",
                parameters=parameters,
                body=body,
            )

    # Literals
    elif token.isdigit():
        left = node("NumericLiteral", value=int(token))

    elif token[:1] in ('"', "'") and token[-1:] == token[:1]:
        left = node("StringLiteral", value=token[1:-1])

    elif token in ("TRUE", "FALSE"):
        left = node(
            "BooleanLiteral",
            value=(token == "TRUE"),
        )

    elif token == "NULL":
        left = node("NullLiteral")

    # Single-parameter arrow function: x => expression
    elif is_identifier(token):
        left = node("Identifier", name=token)

        if peek() == "ARROW":
            consume()

            body = parse_expression(5)

            left = node(
                "ArrowFunctionExpression",
                parameters=[left],
                body=body,
            )

    # Containers
    elif token == "LBRACKET":
        # Implement parse_list_expression() to handle
        # list literals and list comprehensions.
        left = parse_list_expression()

    elif token == "LBRACE":
        # Implement parse_dict_or_set_expression() to
        # distinguish dictionaries, sets and comprehensions.
        left = parse_dict_or_set_expression()

    else:
        raise SyntaxError(
            f"Unexpected token starting an expression: '{token}' "
            f"at position {_state()['cursor'] - 1}"
        )

    # --------------------------------------------------
    # INFIX / POSTFIX EXPRESSIONS
    # --------------------------------------------------

    while True:
        operator = peek()

        # Python-style compound comparison operators
        if operator == "NOT" and peek(1) == "IN":
            operator = "NOT_IN"

        elif operator == "IS" and peek(1) == "NOT":
            operator = "IS_NOT"

        binding_power = BINDING_POWER.get(operator, 0)

        if binding_power <= min_bp:
            break

        # ----------------------------------------------
        # FUNCTION CALLS
        # ----------------------------------------------

        if operator == "LPAREN":
            consume()

            # Implement parse_call_arguments(), including
            # positional, keyword, *args and **kwargs.
            arguments = parse_call_arguments()

            expect("RPAREN")

            left = node(
                "CallExpression",
                callee=left,
                arguments=arguments,
            )
            continue

        # ----------------------------------------------
        # ATTRIBUTE ACCESS
        # ----------------------------------------------

        if operator == "DOT":
            consume()
            attribute = consume()

            if not is_identifier(attribute):
                raise SyntaxError("Expected an attribute name")

            left = node(
                "MemberExpression",
                object=left,
                property=node("Identifier", name=attribute),
                computed=False,
            )
            continue

        # ----------------------------------------------
        # INDEXING / SLICING
        # ----------------------------------------------

        if operator == "LBRACKET":
            consume()

            # Implement parse_subscript() to handle:
            # obj[x], obj[x:y], obj[x:y:z], obj[x, y].
            index = parse_subscript()

            expect("RBRACKET")

            left = node(
                "SubscriptExpression",
                object=left,
                index=index,
            )
            continue

        # ----------------------------------------------
        # CONDITIONAL EXPRESSION
        # ----------------------------------------------

        if operator == "IF":
            consume()

            condition_expr = parse_expression(0)
            expect("ELSE")
            alternative = parse_expression(9)

            left = node(
                "ConditionalExpression",
                consequent=left,
                condition=condition_expr,
                alternative=alternative,
            )
            continue

        # ----------------------------------------------
        # CHAINED COMPARISONS
        # ----------------------------------------------

        if binding_power == 50:
            operators = []
            comparators = []

            while True:
                current = peek()

                if current == "NOT" and peek(1) == "IN":
                    consume()
                    consume()
                    current = "NOT_IN"

                elif current == "IS" and peek(1) == "NOT":
                    consume()
                    consume()
                    current = "IS_NOT"

                elif current in BINDING_POWER and BINDING_POWER[current] == 50:
                    consume()

                else:
                    break

                operators.append(TOKEN_TEXT.get(current, current.lower()))
                comparators.append(parse_expression(50))

            left = node(
                "CompareExpression",
                left=left,
                operators=operators,
                comparators=comparators,
            )
            continue

        # ----------------------------------------------
        # BINARY EXPRESSIONS
        # ----------------------------------------------

        consume()

        # Exponentiation is right-associative.
        # All other binary operators are left-associative.
        right_bp = (
            binding_power - 1
            if operator == "POWER"
            else binding_power
        )

        right = parse_expression(right_bp)

        left = node(
            "BinaryExpression",
            operator=TOKEN_TEXT[operator],
            left=left,
            right=right,
        )

    # Python conditions use truthiness, not == True.
    # Keep the parameter for backwards compatibility.
    return left
