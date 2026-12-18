
# Opcodes

Throughout this documentation, capital letters in [] represent registers. So `[A]` is same as `[register A]`.
The format for mgc bytecode is `OPCODE OPERAND1 OPERAND2 OPERAND3` and in cases where `OPERAND 3` isn't needed, it's written as `0`.

## Artihmatic

```opcode
ADD [result_reg] [A] [B]
SUB [result_reg] [A] [B]
MUL [result_reg] [A] [B]
DIV [result_reg] [A] [B]
```

## LOADING AND STORING

The trailing 0 is present as each opcode must have 4 parts

```opcode
LOAD_CONST [register] [value] 0
LOAD_VAR [register] [slot] 0
STORE_VAR [slot] [register] 0
MOVE [destination register] [source register] 0
```

Locals keep their assigned register for their lifetime. `MOVE` initializes or
updates a local register; identifier expressions refer to that register
directly.

## Debugging

```opcode
PRINT [register]
PRINT_VARIABLE [register containing variable slot]
```

## Flow

```opcode
EQ [output register] [A] [B] ; register = 1 if A == B else 0
LT [output register] [A] [B] ; evaluates A > B
NOT [result register] [A] 0
JMP [register] 0 0; Jump to instruction at index value of register
JIF [condition register] [index register] 0 ; Jump if cond == 0
```
