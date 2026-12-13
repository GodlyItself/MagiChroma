import unittest

import lexer
import parser


def parse_source(source):
    return parser.parse(lexer.lexer(source))


class ParserStatementAndArrowTests(unittest.TestCase):
    def test_list_and_dict_index_reading(self):
        program = parse_source(
            "let items = [10, 20]\n"
            "let lookup = {a: 10}\n"
            "items[1]\n"
            "lookup[key]"
        )

        list_access = program["body"][2]["expression"]
        dict_access = program["body"][3]["expression"]

        self.assertEqual(list_access["type"], "IndexExpression")
        self.assertEqual(list_access["object"]["name"], "items")
        self.assertEqual(list_access["index"]["lower"]["value"], "1")
        self.assertEqual(dict_access["type"], "IndexExpression")
        self.assertEqual(dict_access["object"]["name"], "lookup")
        self.assertEqual(dict_access["index"]["lower"]["name"], "key")

    def test_list_and_dict_index_assignment(self):
        program = parse_source(
            "items[index] = value\n"
            "lookup[key] = 42"
        )

        list_assignment = program["body"][0]
        dict_assignment = program["body"][1]

        self.assertEqual(list_assignment["target"]["type"], "IndexExpression")
        self.assertEqual(list_assignment["target"]["object"]["name"], "items")
        self.assertEqual(dict_assignment["target"]["type"], "IndexExpression")
        self.assertEqual(dict_assignment["target"]["object"]["name"], "lookup")

    def test_newlines_and_semicolons_separate_statements(self):
        program = parse_source("let first = 1\nlet second = 2; let third = 3")

        self.assertEqual(
            [statement["id"]["name"] for statement in program["body"]],
            ["first", "second", "third"],
        )

    def test_parenthesized_arrow_expression_body(self):
        arrow = parse_source("let add = (left, right) => left + right")["body"][0][
            "init"
        ]

        self.assertEqual(arrow["type"], "ArrowFunction")
        self.assertEqual([param["id"]["name"] for param in arrow["params"]], ["left", "right"])
        self.assertTrue(arrow["expression"])
        self.assertEqual(arrow["body"]["type"], "BinaryExpression")

    def test_single_parameter_and_block_arrow_bodies(self):
        program = parse_source(
            "let increment = value => value + 1\nlet run = () => { return 1 }"
        )
        expression_arrow, block_arrow = [
            statement["init"] for statement in program["body"]
        ]

        self.assertEqual(expression_arrow["params"][0]["id"]["name"], "value")
        self.assertTrue(expression_arrow["expression"])
        self.assertFalse(block_arrow["expression"])
        self.assertEqual(block_arrow["body"]["type"], "BlockStatement")

    def test_return_line_ending_terminates_return_statement(self):
        arrow = parse_source("let get = () => { return\n1 }")["body"][0]["init"]
        statements = arrow["body"]["body"]

        self.assertIsNone(statements[0]["expression"])
        self.assertEqual(statements[1]["type"], "ExpressionStatement")

    def test_operator_precedence_and_line_continuation(self):
        program = parse_source("let result = 2 +\n 3 * 4")
        expression = program["body"][0]["init"]

        self.assertEqual(expression["operator"], "+")
        self.assertEqual(expression["right"]["operator"], "*")


if __name__ == "__main__":
    unittest.main()
