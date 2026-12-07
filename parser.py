from token_list import *
from utils_parser import _state, TOKEN_TEXT, BINDING_POWER, _parser_state, peek, node, consume, expect, consume_if, is_identifier, is_number

tokens_list = tokens
def parse_statements():
    state = _state()
    body = []
    while True:
        token = peek()
        if state["terminators"] and token == state["terminators"][-1]:
            consume()
            return body
        if not token:
            if state["terminators"]:
                raise SyntaxError(
                    f"Unterminated block starting before position {state['cursor']}"
                )
            return body
        if token in ("EOL", "SEMICOLON"):
            consume()
            continue
        if token == "RBRACE":
            raise SyntaxError(f"Unexpected 'RBRACE' at position {state['cursor']}")
        statement = parse_statement()
        body.append(statement)


def parse_block(loop=False):
    state = _state()
    expect("LBRACE")
    state["terminators"].append("RBRACE")
    
    if loop:
        state["loop_depth"] = state.get("loop_depth", 0) + 1
        
    try:
        body = parse_statements()
    finally:
        state["terminators"].pop()
        if loop:
            state["loop_depth"] -= 1
            
    block = node("BlockStatement", body=body)
    return block

def parse_statement(export=False):
    match peek():
        case "EXPORT":
            statement = parse_export_statement()
        case "LET" | "CONST":
            statement = parse_variable_declaration()
        case "IF":
            statement = parse_if_statement()
        case "LBRACE":
            statement = parse_block()
        case "FUNCTION":
            statement = parse_function_declaration()
        case "FOR":
            statement = parse_for_statement()
        case "WHILE":
            statement = parse_while_loop() 
        case "TRY" :
            statement = parse_try_catch()
        case "BREAK" :
            statement = parse_break_statement()
        case "MATCH":
            statement = parse_match_case()
        case "CASE":
            statement = SyntaxError("Cannot use CASE  outside of MATCH")
        case "CONTINUE":
            statement = parse_continue_statement()
        case "DO":
            statement = parse_do_statement()
        case "RETURN":
            statement = parse_return_statement()
        case "THROW" | "RAISE":
            statement = parse_throw_or_raise_statement()
        case "IMPORT":
            statement = parse_import_statement()
        case "FROM":
            statement = parse_import_statement()
        case _:
            statement = parse_expression_statement()

    while consume_if("SEMICOLON"):
        pass
    return statement


def _skip_eols():
    while consume_if("EOL"):
        pass


def _is_parenthesized_arrow():
    state = _state()
    if peek() != "LPAREN":
        return False

    depth = 0
    for index in range(state["cursor"], len(state["tokens"])):
        token = state["tokens"][index]
        if token == "LPAREN":
            depth += 1
        elif token == "RPAREN":
            depth -= 1
            if depth == 0:
                following = state["tokens"][index + 1:]
                while following and following[0] == "EOL":
                    following = following[1:]
                return bool(following) and following[0] == "ARROW"
    return False


def parse_continue_statement():
    state = _state()
    if state.get("loop_depth", 0) == 0:
        raise SyntaxError("Cannot use CONTINUE outside of loop")
    consume()
    return node("ContinueStatement")

def parse_variable_declaration():
    kind = consume()
    name = consume()
    if not is_identifier(name):
        raise SyntaxError(
            f"Expected a variable name, but found '{name}' "
            f"at position {_state()['cursor'] - 1}"
        )

    annotation = None
    if peek() == "COLON":
        consume()
        annotation = consume()
        if annotation not in types:
            raise SyntaxError(f"Unknown variable type '{annotation}'")

    initializer = None
    if peek() == "ASSIGN":
        consume()
        initializer = parse_expression()

    identifier = node("Identifier", name=name)
    declaration = node(
        "VariableDeclaration",
        kind=TOKEN_TEXT[kind],
        id=identifier,
        annotation=annotation,
        init=initializer,
    )
    return declaration


def parse_if_statement():
    expect("IF")
    test = parse_expression(condition=True)
    consequent = parse_block()

    elif_branches = []
    while peek() == "ELIF":
        consume()
        elif_test = parse_expression()
        elif_body = parse_block()
        elif_branches.append((elif_test, elif_body))

    if peek() == "ELSE":
        consume()
        alternate = parse_block()
    else:
        alternate = None

    for elif_test, elif_body in reversed(elif_branches):
        alternate = node(
            "IfStatement",
            test=elif_test,
            consequent=elif_body,
            alternate=alternate,
        )

    statement = node(
        "IfStatement",
        test=test,
        consequent=consequent,
        alternate=alternate,
    )
    return statement


def parse_expression_statement():
    expression = parse_expression()
    if peek() == "ASSIGN":
        if expression["type"] != "Identifier":
            raise SyntaxError("Only variables can be assigned to")
        consume()
        value = parse_expression()
        statement = node(
            "AssignmentStatement",
            target=expression,
            value=value,
        )
        return statement
    elif peek() == "PLUS_ASSIGN":
        return node()
    statement = node("ExpressionStatement", expression=expression)
    return statement


def parse_function_declaration(arrow=False):
    if not arrow:
        expect("FUNCTION")
        name = consume()
        
        if not is_identifier(name):
            raise SyntaxError(
                f"Expected a function name, but found '{name}' "
                f"at position {_state()['cursor'] - 1}"
            )
    else:
        name = None
    
    expect("LPAREN")
    parameters = []
    while peek() != "RPAREN":
        if not peek():
            raise SyntaxError(f"Unterminated parameter list for function '{name}'")
        _skip_eols()
        if peek() == "RPAREN":
            break
        parameter_name = consume()
        if not is_identifier(parameter_name):
            raise SyntaxError(
                f"Expected a parameter name, but found '{parameter_name}' "
                f"at position {_state()['cursor'] - 1}"
            )
        if any(
            parameter["id"]["name"] == parameter_name for parameter in parameters
        ):
            raise SyntaxError(
                f"Duplicate parameter '{parameter_name}' in function '{name}'"
            )
        
        annotation = None
        if peek() == "COLON":
            consume()
            annotation = consume()
            if annotation not in types:
                raise SyntaxError(f"Unknown parameter type '{annotation}'")
        
        identifier = node("Identifier", name=parameter_name)
        parameter = node(
            "Parameter",
            id=identifier,
            annotation=annotation,
        )
        parameters.append(parameter)
        if peek() != "RPAREN":
            expect("COMMA")
    consume()
    identifier = node("Identifier", name=name if name else None)
    if arrow:
        _skip_eols()
        expect("ARROW")

        expression_body = peek() != "LBRACE"
        body = parse_expression() if expression_body else parse_block()
        return node(
            "ArrowFunction",
            id=identifier,
            params=parameters,
            body=body,
            expression=expression_body,
        )

    body = parse_block()
    declaration = node(
        "FunctionDeclaration",
        id=identifier,
        params=parameters,
        body=body,
    )
    return declaration


def parse_for_statement(): 
    expect("FOR")
    test = parse_expression(condition=True)
    body = parse_block(loop=True)
    statement = node(
        "ForStatement",
        test=test,
        body=body,
    )
    return statement


def parse_while_loop():
    expect("WHILE")
    test = parse_expression(condition=True)
    body = parse_block(loop=True)
    statement = node(
        "WhileStatement",
        test=test,
        body=body, 
    )
    return statement

def parse_try_catch():
    expect("TRY")
    try_body = parse_block()
    catch_clauses = []

    while peek() == "CATCH":
        expect("CATCH")
        condition = None

        if peek() == "LPAREN":
            expect("LPAREN")
            condition = parse_expression(condition=False)
            expect("RPAREN")
        elif peek() != "LBRACE":
            condition = parse_expression(condition=False)

        body = parse_block()
        catch_clauses.append(
            node("CatchClause", condition=condition, body=body)
        )
    final_statement = []
    if peek() == "FINALLY":
        expect("FINALLY")
        final_statement = parse_block()

    if not catch_clauses:
        raise SyntaxError("Expected at least one 'catch' block after 'try'")

    return node(
        "TryStatement",
        try_body=try_body,
        catch_clauses=catch_clauses,
        final_statement=final_statement
    )

def parse_break_statement():
    expect("BREAK")
    return node(
        "BreakStatement"
    ) 

def parse_match_case():
    expect("MATCH")
    to_match = parse_expression()
    expect("LBRACE")
    
    cases = {}
    case_id = 0
    while peek() == "CASE":
        expect("CASE")
        case_expr = parse_expression() 
        case_block = parse_block()
        cases[case_id] = case_block
        print(f'cases are {cases}')

    default : bool = False
    if peek() == 'DEFAULT':
        default = True
        expect("DEFAULT")
        default_block = parse_block()
        expect("RBRACE")
        
    return node(
        "MatchCaseStatement",
        MatchExpression=to_match,
        case_expr=case_expr,
        Cases=cases,
        Default=default_block if default else None
    )

def parse_do_statement():
    expect("DO")
    body=parse_block()
    #expect("RPAREN")
    expect("WHILE")
    condition=parse_expression(condition=True)

    return node(
        "DoWhileStatement",
        body=body,
        condition=condition
    )

def parse_return_statement():
    expect("RETURN")
    if peek() in ("EOL", "SEMICOLON", "RBRACE", ""):
        return node("ReturnStatement", expression=None)
    return_statement = parse_expression()
    return node(
        "ReturnStatement",
        expression=return_statement
    )

def parse_throw_or_raise_statement():
    consume() #consume RAISE or THROW
    throw = parse_expression()
    return node(
        "ThrowStatement",
        throw = throw
    )

def parse_export_statement():
    expect("EXPORT")
    export_stuff = parse_statement()
    export_stuff["export"] = True
    return export_stuff

def parse_import_statement(): ##lowk peek code; pun intended.
    from_file = None
    import_stuff = []
    import_all = False

    if peek() == "FROM":
        consume()

        from_file = consume()

        if not is_identifier(from_file):
            raise SyntaxError("Expected a valid module name")

        expect("IMPORT")

        if peek() == "ALL":
            consume()
            import_all = True

    elif peek() == "IMPORT":
        consume()

    else:
        raise SyntaxError("Expected 'FROM' or 'IMPORT'")

    if not import_all:
        while True:
            name = consume()

            if not is_identifier(name):
                raise SyntaxError("Expected a valid import name")

            import_stuff.append(name)

            if peek() != "COMMA":
                break

            consume()

    return node(
        "ImportStatement",
        origin=from_file,
        importables=import_stuff,
        import_all=import_all
    )

def parse_expression(condition=False, min_binding_power=0):
    state = _state()
    _skip_eols()
    token = peek()

    if not token:
        raise SyntaxError(f"Expected an expression at position {state["cursor"]}")

    if token == "LPAREN":
        if _is_parenthesized_arrow():
            return parse_function_declaration(arrow=True)
        consume()
        expression = parse_expression()
        _skip_eols()
        expect("RPAREN")
        left = expression
    elif token in ("NOT", "BANG", "MINUS", "PLUS"):
        operator = consume()
        left = node(
            "UnaryExpression",
            operator=TOKEN_TEXT[operator],
            argument=parse_expression(min_binding_power=70),
        )
    elif is_number(token):
        consume()
        left = node("NumericLiteral", value=token)
    elif token.startswith(("'", '"')):
        consume()
        left = node("StringLiteral", value=token[1:-1])
    elif is_identifier(token):
        name = consume()
        if peek() == "ARROW":
            parameter = node(
                "Parameter",
                id=node("Identifier", name=name),
                annotation=None,
            )
            consume()
            expression_body = peek() != "LBRACE"
            body = parse_expression() if expression_body else parse_block()
            return node(
                "ArrowFunction",
                id=node("Identifier", name=None),
                params=[parameter],
                body=body,
                expression=expression_body,
            )
        left = node("Identifier", name=name)
    else:
        raise SyntaxError(
            f"Expected an expression, but found '{token}' "
            f"at position {state['cursor']}"
        )

    while True:
        token = peek()
        if token == "LPAREN":
            consume()
            arguments = []
            _skip_eols()
            while peek() != "RPAREN":
                if not peek():
                    raise SyntaxError("Unterminated argument list")
                arguments.append(parse_expression())
                _skip_eols()
                if peek() != "RPAREN":
                    expect("COMMA")
                    _skip_eols()
            consume()
            left = node("CallExpression", callee=left, arguments=arguments)
            continue

        binding_power = BINDING_POWER.get(token, 0)
        if binding_power == 0:
            break
        if binding_power <= min_binding_power:
            break

        operator = consume()
        _skip_eols()
        right_binding_power = (
            binding_power - 1 if operator == "POWER" else binding_power
        )
        right = parse_expression(min_binding_power=right_binding_power)
        left = node(
            "BinaryExpression",
            operator=TOKEN_TEXT[operator],
            left=left,
            right=right,
        )

    return left


def parse(input_):
    state = {
        "tokens": input_,
        "cursor": 0,
        "terminators": [],
    }
    state_token = _parser_state.set(state)
    try:
        body = parse_statements()
        program = node("Program", body=body)
        return program
    finally:
        _parser_state.reset(state_token)
