from enum import Enum, auto

from lexer.lexer import lexer
from parser.parser import parse


def AST(code):
    return parse(lexer(code))

class Opcodes(Enum):
    LOAD_CONST = auto()
    ADD = auto()
    ADD_D = auto()
    SUB = auto()
    SUB_D = auto()
    MUL = auto()
    MUL_D = auto()
    DIV = auto()
    DIV_D = auto()
    POW = auto()
    POW_D = auto()
    PRINT_VALUE = auto()
    PRINT_VARIABLE = auto()
    EQ = auto()
    EQ_D = auto()
    LT = auto()
    LT_D = auto()
    NOT = auto()
    NOT_D = auto()
    JMP = auto()
    JMP_D = auto()
    JIF = auto()
    MOVE = auto()

null = None

class Bytecoder:
    """
    It is used to convert AST from `parser.py` to bytecode for the VM
    """

    def __init__(self):
        self.AST: dict = {} #the AST input
        self.code_list = [] #the final opcode-operands list
        self.variable_register: dict[str, int] = {}
        self.allocated_registers: set[int] = set()
        self.permanent_registers: set[int] = set()
        self.register_count = 0
        self.bytecode: list[object] = []

    def num(self, s):
        s = s.strip()

        try:
            return int(s)
        except ValueError:
            pass

        try:
            return float(s)
        except ValueError:
            pass

        try:
            return complex(s)
        except ValueError:
            raise ValueError(
                f"Cannot convert '{s}' to an int, float, or complex number."
            )

    def input(self, ast):
        self.AST = ast

    def ralloc(self, var=False):
        reg = 0
        while reg in self.allocated_registers:
            reg += 1
        self.allocated_registers.add(reg)
        if var:
            self.permanent_registers.add(reg)
        self.register_count = max(self.register_count, reg + 1)
        return reg

    def rfree(self, reg):
        if reg not in self.allocated_registers:
            raise ValueError(f"Register {reg} is not allocated")
        if reg in self.permanent_registers:
            return
        self.allocated_registers.remove(reg)

    def recursive_bytecoder(self, node, target_reg=None):
        if node["type"] == "NumericLiteral":
            reg = target_reg if target_reg is not None else self.ralloc()
            return [Opcodes.LOAD_CONST, reg, node["value"], 0], reg

        elif node["type"] == "Identifier":
            source_reg = self.variable_register[node["name"]]
            if target_reg is None or target_reg == source_reg:
                return [], source_reg
            return [Opcodes.MOVE, target_reg, source_reg, 0], target_reg

        elif node["type"] == "List":
            if node["comp"] is not None:
                raise ValueError("List comprehensions are not supported yet")

            list_reg = self.ralloc()
            code = [Opcodes.NEWLIST, list_reg, 0, 0]

            for element in node["elements"]:
                element_code, element_reg = self.recursive_bytecoder(element)
                code.extend(element_code)
                code.extend([Opcodes.LIST_APPEND, list_reg, element_reg, 0])
                self.rfree(element_reg)

            return code, list_reg

        elif node["type"] == "BinaryExpression":
            operator = node["operator"]

            match operator:
                case "+":
                    register_opcode = Opcodes.ADD
                    immediate_opcode = Opcodes.ADD_D
                case "-":
                    register_opcode = Opcodes.SUB
                    immediate_opcode = Opcodes.SUB_D
                case "*":
                    register_opcode = Opcodes.MUL
                    immediate_opcode = Opcodes.MUL_D
                case "/":
                    register_opcode = Opcodes.DIV
                    immediate_opcode = Opcodes.DIV_D
                case "**":
                    register_opcode = Opcodes.POW
                    immediate_opcode = Opcodes.POW_D
                case _:
                    raise ValueError(
                        f"Unsupported binary operator: {operator}"
                    )

            left = node["left"]
            right = node["right"]
            if left["type"] == "NumericLiteral" and right["type"] == "NumericLiteral":
                result_reg = target_reg if target_reg is not None else self.ralloc()
                return [
                    immediate_opcode,
                    result_reg,
                    left["value"],
                    right["value"],
                ], result_reg

            left_code, left_reg = self.recursive_bytecoder(left)
            right_code, right_reg = self.recursive_bytecoder(right)
            result_reg = target_reg if target_reg is not None else self.ralloc()
            code = (
                left_code
                + right_code
                + [register_opcode, result_reg, left_reg, right_reg]
            )
            self.rfree(left_reg)
            self.rfree(right_reg)
            return code, result_reg

        raise ValueError(f"Unsupported expression node: {node['type']}")

    def generate_code(self):
        self.bytecode = []
        self.variable_register = {}
        self.allocated_registers.clear()
        self.permanent_registers.clear()
        self.register_count = 0
        self.code_list = self.AST["body"]
        for node in self.code_list:
            match node["type"]:
                case "VariableDeclaration":
                    if node["kind"] != "let":
                        raise ValueError(
                            f"Unsupported declaration kind: {node['kind']}"
                        )
                    name = node["id"]["name"]
                    if name not in self.variable_register:
                        self.variable_register[name] = self.ralloc(var=True)
                    variable_reg = self.variable_register[name]
                    expression_code, result_reg = self.recursive_bytecoder(
                        node["init"], variable_reg
                    )
                    self.bytecode.extend(expression_code)
                    self.rfree(result_reg)

                case "AssignmentStatement":
                    name = node["target"]["name"]
                    variable_reg = self.variable_register[name]
                    expression_code, result_reg = self.recursive_bytecoder(
                        node["value"], variable_reg
                    )
                    self.bytecode.extend(expression_code)
                    self.rfree(result_reg)

                case "ExpressionStatement":
                    expression_code, result_reg = self.recursive_bytecoder(
                        node["expression"]
                    )
                    self.bytecode.extend(expression_code)
                    self.rfree(result_reg)

                case statement_type:
                    raise ValueError(f"Unsupported statement type: {statement_type}")

        return self.bytecode


def bytecode(code):
    bytecoder = Bytecoder()
    bytecoder.input(AST(code))
    # print(AST(code))
    # bytecoder.input(AST(code))
    return bytecoder.generate_code()