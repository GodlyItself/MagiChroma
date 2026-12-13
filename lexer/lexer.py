from .token_list import tokens


def lexer(code: str):
    tokens_list = []
    cursor = 0
    length = len(code)

    # Sort operators by length descending to match longer operators (like '==') before shorter ones.
    # Filter out alphabetical keywords from this specific operator check.
    operators = [k for k in tokens.keys() if not (k[0].isalpha() or k[0] == '_')]
    operators.sort(key=len, reverse=True)

    while cursor < length:
        char = code[cursor]

        # Preserve line endings as statement separators. Treat CRLF as one line break.
        if char in "\r\n":
            if char == "\r" and cursor + 1 < length and code[cursor + 1] == "\n":
                cursor += 1
            tokens_list.append("EOL")
            cursor += 1
            continue

        # Skip non-newline whitespace.
        if char.isspace():
            cursor += 1
            continue

        if char == '"' or char == "'":
            quote_type = char
            start = cursor
            cursor += 1
            escaped = False
            while cursor < length:
                current = code[cursor]
                cursor += 1
                if current == quote_type and not escaped:
                    break
                if current == "\\" and not escaped:
                    escaped = True
                else:
                    escaped = False
            else:
                raise SyntaxError(f"Unterminated string starting at position {start}")

            tokens_list.append(code[start:cursor])
            continue

        # Match multi-character or single-character operators.
        matched_operator = False
        for op in operators:
            op_len = len(op)
            if code[cursor:cursor + op_len] == op:
                tokens_list.append(tokens[op])
                cursor += op_len
                matched_operator = True
                break
        if matched_operator:
            continue

        # Handle identifiers and keywords (like 'let').
        if char.isalpha() or char == '_':
            word = ""
            while cursor < length and (code[cursor].isalnum() or code[cursor] == '_'):
                word += code[cursor]
                cursor += 1

            if word in tokens:
                tokens_list.append(tokens[word])
            else:
                tokens_list.append(word)
            continue

        # Handle numbers.
        if char.isdigit():
            number = ""
            while cursor < length and code[cursor].isdigit():
                number += code[cursor]
                cursor += 1
            tokens_list.append(number)
            continue

        raise SyntaxError(f"Unexpected character: {char}")

    return tokens_list
