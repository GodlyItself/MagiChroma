from enum import Enum, auto


class Opcodes(Enum):
    LOAD_CONST = auto()
    

code = []
variables = {}

class Bytecoder:
    """
    #The Bytecoder
    It is used to convert AST from `parser.py` to bytecode for the VM
    """
    
    def init(self):
        self.AST : dict = {}
        self.code_list = []
        self.current_node : dict = {}
        self.current_node_value : int = 0
        self.variable_slot = {}
        self.registers = [0] * 16
    
    def input(self, ast):
        self.AST = ast
    
    def ralloc(self):
        """ralloc means register allocation"""
        try:
            index = self.registers.index(0)
            self.registers[self.registers.index(0)] += 1
            return index
        except ValueError:
            return -1
    
    def recursive_bytecoder(self, node):
        if node["type"] == "NumericLiteral":
            return node["value"]
        elif node["type"] == "BinaryExpression":
            left_side = self.recursive_bytecoder(node["left"])
            right_side = self.recursive_bytecoder(node["right"])
            match node["operator"]:
                case "+":
                    return left_side + right_side
                case "-":
                    return left_side - right_side
                case "*":
                    return left_side * right_side
                case "/":
                    return left_side / right_side
    
    def generate_code(self):
        self.code_list = self.AST["body"]
        for node in self.code_list:
            if node["type"] == "VariableDeclaration" :
                if node["kind"] == "let":
                    name = node["id"]["name"]
                    value = self.recursive_bytecoder(node["init"])
                    variables[name] = value
        print(variables)


if __name__ == "__main__":
    bytecoder = Bytecoder()
    bytecoder.input({
    "type": "Program",
    "body": [
        {
            "type": "VariableDeclaration",
            "kind": "let",
            "id": {
                "type": "Identifier",
                "name": "x"
            },
            "annotation": None,
            "init": {
                "type": "BinaryExpression",
                "operator": "+",
                "left": {
                    "type": "NumericLiteral",
                    "value": "1"
                },
                "right": {
                    "type": "NumericLiteral",
                    "value": "1"
                }
            }
        }
    ]
})
    bytecoder.generate_code()