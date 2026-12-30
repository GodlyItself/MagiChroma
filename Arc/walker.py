from Opcodes import Opcodes

null = None


registers: list[object] = []


def new_context(body: list[dict] | dict) -> dict:
    if isinstance(body, dict):
        body = body["body"]

    names = []
    for node in body:
        if node["type"] == "VariableDeclaration" and node["id"]["type"] == "Identifier":
            name = node["id"]["name"]
            if name not in names:
                names.append(name)

    variables = {name: reg for reg, name in enumerate(names)}
    return {
        "variables": variables,
        "local_count": len(names),
        "temp_count": 0,
        "max_registers": len(names),
        "constants": [],
    }


def ralloc(context: dict, var: str | None = None) -> int:
    if var is not None:
        return context["variables"][var]

    reg = context["local_count"] + context["temp_count"]
    context["temp_count"] += 1
    context["max_registers"] = max(context["max_registers"], reg + 1)
    return reg


def rfree(context: dict, reg: int) -> None:
    if not isinstance(reg, int) or reg < 0:
        raise ValueError(f"Invalid register {reg}")
    if reg < context["local_count"]:
        return

    top = context["local_count"] + context["temp_count"] - 1
    if reg != top:
        raise ValueError(f"Temporary register {reg} is not at the top of the stack")
    context["temp_count"] -= 1


def recursive_bytecoder(code, context: dict):
    match code["type"]: #type of code line

        case "NumericLiteral":
            return code["value"]

        case "VariableDeclaration":#obv

            match code["id"]["type"]:

                case "Identifier": #direct variable
                    name = code["id"]["name"]
                    reg = ralloc(context, var=name)
                    value = recursive_bytecoder(code["init"], context)
                    constant_index = len(context["constants"])
                    context["constants"].append(value)
                    return [Opcodes.LOAD_CONST, reg, constant_index, 0]




def execute(code, constants: list[object]) -> None:
    """Arc 'Reactor' (see what i did there lol)
    Executes 4 instructions at a call"""

    a,b,c = code[1:4]

    match code[0]:

        case Opcodes.LOAD_CONST:
            if a >= len(registers):
                registers.extend([None] * (a + 1 - len(registers)))
            registers[a] = constants[b]

        case Opcodes.ADD:
            registers[a] = registers[b] + registers[c]

        case Opcodes.ADDr:
            registers[a] = b + c

        case Opcodes.SUB:
            registers[a] = registers[b] - registers[c]


def main(AST: dict) -> tuple[list, dict]:
    """
    The main function for generating bytecode from AST and interpreting/caching it on the go!
    """

    context = new_context(AST["body"])
    AST = AST["body"]
    instruction_list : list = []
    for node in AST:
        current_code = recursive_bytecoder(node, context)
        execute(current_code, context["constants"])
        instruction_list.append(current_code)
    return instruction_list, context


main({
    "type": "Program",
    "body": [
        {
            "type": "VariableDeclaration",
            "kind": "let",
            "id": {
                "type": "Identifier",
                "name": "x"
            },
            "annotation": null,
            "init": {
                "type": "NumericLiteral",
                "value": 1
            }
        },
        {
            "type": "AssignmentStatement",
            "target": {
                "type": "Identifier",
                "name": "x"
            },
            "value": {
                "type": "BinaryExpression",
                "operator": "+",
                "left": {
                    "type": "NumericLiteral",
                    "value": 1
                },
                "right": {
                    "type": "NumericLiteral",
                    "value": 2
                }
            },
            "operator": "="
        }
    ]
})