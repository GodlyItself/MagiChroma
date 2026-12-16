"""
The Inbuilt Class-1 Engine
"""

from bytecode.bytecode import Opcodes

registers = [0] * 16 #The number of total variables, to edit here also edit bytecode.py:29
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

            case Opcodes.PRINT:
                print(registers[a])

            case Opcodes.STORE_VAR:
                if a >= len(variables):
                    variables.extend([None] * (a + 1 - len(variables)))
                variables[a] = registers[b]

            case Opcodes.LOAD_VAR:
                registers[a] = variables[b]

            case Opcodes.JMP:
                next_pc = a

            case Opcodes.JIF:
                if not registers[a]:
                    next_pc = b

        pc = next_pc