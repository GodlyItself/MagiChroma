"""
The Inbuilt Engine
"""

from bytecode.bytecode import Opcodes

registers: list[object] = []

REGISTER_OPERANDS = {
    Opcodes.LOAD_CONST: (0,),
    Opcodes.MOVE: (0, 1),
    Opcodes.ADD: (0, 1, 2),
    Opcodes.ADD_D: (0,),
    Opcodes.SUB: (0, 1, 2),
    Opcodes.SUB_D: (0,),
    Opcodes.MUL: (0, 1, 2),
    Opcodes.MUL_D: (0,),
    Opcodes.DIV: (0, 1, 2),
    Opcodes.DIV_D: (0,),
    Opcodes.POW: (0, 1, 2),
    Opcodes.POW_D: (0,),
    Opcodes.PRINT_VALUE: (0,),
    Opcodes.PRINT_VARIABLE: (0,),
    Opcodes.EQ: (0, 1, 2),
    Opcodes.EQ_D: (0,),
    Opcodes.LT: (0, 1, 2),
    Opcodes.LT_D: (0,),
    Opcodes.NOT: (0, 1),
    Opcodes.NOT_D: (0,),
    Opcodes.JMP: (0,),
    Opcodes.JIF: (0, 1),
}

def execute(code: list[object]) -> None:
    pc = 0
    if len(code) % 4:
        raise ValueError("Bytecode must contain complete 4-item instructions")
    else:
        instruction_count = len(code) // 4

    required_register_count = 0
    for offset in range(0, len(code), 4):
        opcode, a, b, c = code[offset:offset + 4]
        for operand_index in REGISTER_OPERANDS.get(opcode, ()):
            operand = (a, b, c)[operand_index]
            if isinstance(operand, int):
                required_register_count = max(required_register_count, operand + 1)
    if len(registers) < required_register_count:
        registers.extend([None] * (required_register_count - len(registers)))

    while pc < instruction_count:
        offset = pc * 4
        opcode, a, b, c = code[offset:offset + 4]
        next_pc = pc + 1

        match opcode:
            case Opcodes.LOAD_CONST:
                registers[a] = b

            case Opcodes.MOVE:
                registers[a] = registers[b]

            case Opcodes.ADD:
                registers[a] = registers[b] + registers[c]

            case Opcodes.ADD_D:
                registers[a]  = b + c

            case Opcodes.SUB:
                registers[a] = registers[b] - registers[c]

            case Opcodes.SUB_D:
                registers[a] = b - c

            case Opcodes.MUL:
                registers[a] = registers[b] * registers[c]

            case Opcodes.MUL_D:
                registers[a] = b * c

            case Opcodes.DIV:
                registers[a] = registers[b] / registers[c]

            case Opcodes.DIV_D:
                registers[a] = b / c

            case Opcodes.POW:
                registers[a] = registers[b] ** registers[c]

            case Opcodes.POW_D:
                registers[a] = b ** c

            case Opcodes.PRINT_VALUE:
                print(registers[a])

            case Opcodes.PRINT_VARIABLE:
                print(registers[a])

            case Opcodes.EQ:
                registers[a] = 1 if registers[b] == registers[c] else 0

            case Opcodes.EQ_D:
                registers[a] = 1 if b == c else 0

            case Opcodes.LT:
                registers[a] = 1 if registers[b] < registers[c] else 0

            case Opcodes.LT_D:
                registers[a] = 1 if b < c else 0

            case Opcodes.NOT:
                registers[a] = 1 if registers[b] == 0 else 0

            case Opcodes.NOT_D:
                registers[a] = 1 if b == 0 else 0

            case Opcodes.JMP:
                next_pc = registers[a]

            case Opcodes.JMP_D:
                next_pc = a

            case Opcodes.JIF:
                if not registers[a]:
                    next_pc = registers[b]

        pc = next_pc