import unittest

from bytecode import Bytecoder, Opcodes


class RegisterAllocationTests(unittest.TestCase):
    def test_zero_literal_does_not_make_its_register_look_free(self):
        bytecoder = Bytecoder()

        instructions, result_reg = bytecoder.recursive_bytecoder(
            {"type": "NumericLiteral", "value": 0}
        )

        self.assertEqual(instructions, [Opcodes.LOAD_CONST, 0, 0, 0])
        self.assertEqual(result_reg, 0)
        self.assertEqual(bytecoder.ralloc(), 1)

    def test_register_exhaustion_raises_and_freed_register_can_be_reused(self):
        bytecoder = Bytecoder()
        registers = [bytecoder.ralloc() for _ in range(bytecoder.REGISTER_COUNT)]

        with self.assertRaisesRegex(RuntimeError, "Register exhaustion"):
            bytecoder.ralloc()

        bytecoder.rfree(registers[0])
        self.assertEqual(bytecoder.ralloc(), registers[0])

    def test_nested_expression_uses_the_inner_result_register(self):
        bytecoder = Bytecoder()
        expression = {
            "type": "BinaryExpression",
            "operator": "*",
            "left": {
                "type": "BinaryExpression",
                "operator": "+",
                "left": {"type": "NumericLiteral", "value": 1},
                "right": {"type": "NumericLiteral", "value": 2},
            },
            "right": {"type": "NumericLiteral", "value": 3},
        }

        instructions, result_reg = bytecoder.recursive_bytecoder(expression)

        self.assertEqual(instructions[-4:], [Opcodes.MUL, 1, 2, 0])
        self.assertEqual(result_reg, 1)
        self.assertEqual(bytecoder.allocated_registers, {result_reg})


class BytecodeGenerationTests(unittest.TestCase):
    def test_declaration_and_expression_release_temporary_registers(self):
        bytecoder = Bytecoder()
        bytecoder.input(
            {
                "type": "Program",
                "body": [
                    {
                        "type": "VariableDeclaration",
                        "kind": "let",
                        "id": {"type": "Identifier", "name": "x"},
                        "init": {"type": "NumericLiteral", "value": 0},
                    },
                    {
                        "type": "ExpressionStatement",
                        "expression": {
                            "type": "BinaryExpression",
                            "operator": "+",
                            "left": {"type": "Identifier", "name": "x"},
                            "right": {"type": "NumericLiteral", "value": 2},
                        },
                    },
                ],
            }
        )

        bytecode = bytecoder.generate_code()

        self.assertEqual(
            bytecode,
            [
                Opcodes.LOAD_CONST, 0, 0, 0,
                Opcodes.STORE_VAR, 0, 0, 0,
                Opcodes.LOAD_VAR, 0, 0, 0,
                Opcodes.LOAD_CONST, 1, 2, 0,
                Opcodes.ADD, 2, 0, 1,
            ],
        )
        self.assertEqual(bytecoder.allocated_registers, set())


if __name__ == "__main__":
    unittest.main()
