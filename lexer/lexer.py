import re

from .token_list import tokens


_DIGITS = r"[0-9](?:_?[0-9])*"
_EXPONENT = rf"[eE][+-]?{_DIGITS}"
_NUMBER = re.compile(
    rf"(?:"
    rf"0[xX][0-9a-fA-F](?:_?[0-9a-fA-F])*"
    rf"|0[bB][01](?:_?[01])*"
    rf"|0[oO][0-7](?:_?[0-7])*"
    rf"|{_DIGITS}(?:\.(?:{_DIGITS})?)?(?:{_EXPONENT})?[jJ]?"
    rf"|\.(?:{_DIGITS})(?:{_EXPONENT})?[jJ]?"
    rf")"
)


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

        # Keep numeric literals as one token, including decimal and imaginary forms.
        if char.isdigit() or (
            char == "." and cursor + 1 < length and code[cursor + 1].isdigit()
        ):
            match = _NUMBER.match(code, cursor)
            if match is None:
                raise SyntaxError(f"Invalid number starting at position {cursor}")
            cursor = match.end()
            if cursor < length and (code[cursor].isalnum() or code[cursor] == "_"):
                raise SyntaxError(f"Invalid number starting at position {match.start()}")
            tokens_list.append(match.group())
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

        raise SyntaxError(f"Unexpected character: {char}")

    return tokens_list
