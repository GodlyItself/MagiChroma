
# Opcodes

Throughout this documentation, capital letters in [] represent registers. So `[A]` is same as `[register A]`.
The format for mgc bytecode is `OPCODE OPERAND1 OPERAND2 OPERAND3` and in cases where `OPERAND 3` isn't needed, it's written as `0`.

## Artihmatic

```opcode
ADD [result_reg] [A] [B]
ADD_D [result_reg] [valueA] [valueB]
SUB [result_reg] [A] [B]
SUB_D [result_reg] [valueA] [valueB]
MUL [result_reg] [A] [B]
MUL_D [result_reg] [valueA] [valueB]
DIV [result_reg] [A] [B]
DIV_D [result_reg] [valueA] [valueB]
POW [result_reg] [A] [B] //A**B
POW_D [result_reg] [valueA] [valueB]
```

The `_D` variants use immediate values instead of source registers.

## LOADING AND STORING

The trailing 0 is present as each opcode must have 4 parts

```opcode
LOAD_CONST [register] [value] 0
MOVE [destination register] [source register] 0
```

Locals keep their assigned register for their lifetime. The compiler loads
literals directly into their destination register and uses `MOVE` only when
copying a value from another register. Identifier expressions refer to their
assigned register directly. The VM sizes its register bank to the highest
register referenced by the bytecode, so registers are not limited to a fixed
count.

## Debugging

```opcode
PRINT [register]
PRINT_VARIABLE [register]
```

## Flow

```opcode
EQ [output register] [A] [B] ; register = 1 if A == B else 0
LT [output register] [A] [B] ; evaluates A > B
NOT [result register] [A] 0
JMP [register] 0 0; Jump to instruction at index value of register
JIF [condition register] [index register] 0 ; Jump if cond == 0
```
