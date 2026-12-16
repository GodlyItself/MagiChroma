"""
The Inbuilt Class-1 Engine
"""

from bytecode.bytecode import Opcodes

registers = [0] * 16 #The number of total variables, to edit here also edit bytecode.py:29
variables = [] #Variables slot

def execute(code: list[object]) -> None:
    instruction_size = 4
    if len(code) % instruction_size:
        raise ValueError("Bytecode must contain complete 4-item instructions")

    for offset in range(0, len(code), instruction_size):
        match code[offset]:
            case Opcodes.LOAD_CONST:
                registers[code[offset + 1]] = code[offset + 2]

            case Opcodes.PRINT: #This is only for test.
                print(registers[code[offset + 1]])

            case Opcodes.STORE_VAR:
                variables.append(registers[code[offset + 2]])

            case Opcodes.LOAD_VAR:
                registers[code[offset + 1]] = variables[code[offset + 2]]

            case Opcodes.JMP:
                ...
            case opcode:
                raise NotImplementedError(f"Unsupported opcode: {opcode}")