"""
The Inbuilt Class-1 Engine
"""

from bytecode.bytecode import Bytecoder, Opcodes

registers = [0] * Bytecoder.REGISTER_COUNT
variables = [] #Variables slot

def execute(code: list[object]) -> None:
    pc = 0
    if len(code) % 4:
        raise ValueError("Bytecode must contain complete 4-item instructions")
    else:
        instruction_count = len(code) // 4

    while pc < instruction_count:
        offset = pc * 4
        opcode, a, b, c = code[offset:offset + 4]
        next_pc = pc + 1

        match opcode:
            case Opcodes.LOAD_CONST:
                registers[a] = b

            case Opcodes.LOAD_VAR:
                registers[a] = variables[b]

            case Opcodes.STORE_VAR:
                if registers[a] >= len(variables):
                    variables.extend([None] * (registers[a] + 1 - len(variables)))
                variables[a] = registers[b]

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

            case Opcodes.PRINT_VALUE:
                print(registers[a])

            case Opcodes.PRINT_VARIABLE:
                print(variables[a])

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