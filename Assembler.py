# ================= 22-bit MIPS-like Assembler =================

# ---------- OPCODE MAP ----------
opcode_map = {
    "SRL": "0000",
    "OR": "0001",
    "NOR": "0010",
    "BEQ": "0011",
    "ADDi": "0100",
    "AND": "0101",
    "SUB": "0110",
    "SLL": "0111",
    "JMP": "1000",
    "LW": "1001",
    "BNE": "1010",
    "NOP": "1011",
    "SW": "1100",
    "SLT": "1101",
    "ADD": "1110"
}

# ---------- REGISTER (R0–R15) ----------
def reg_to_bin(reg):
    try:
        num = int(reg.replace("R", ""))
        if num < 0 or num > 15:
            raise ValueError
        return format(num, '04b')
    except:
        raise Exception(f"Invalid register: {reg}")

# ---------- IMMEDIATE (10-bit signed) ----------
def imm_to_bin(val):
    if val < -512 or val > 511:
        raise Exception(f"Immediate out of range (-512 to 511): {val}")
    if val < 0:
        val = (1 << 10) + val
    return format(val, '010b')

# ---------- JUMP ADDRESS (18-bit) ----------
def addr_to_bin(val):
    if val < 0 or val > (2**18 - 1):
        raise Exception(f"Jump address out of range: {val}")
    return format(val, '018b')

# ---------- ASSEMBLER CORE ----------
def assemble(line, line_num):
    parts = line.split()

    if len(parts) == 0:
        return None

    inst = parts[0]

    if inst not in opcode_map:
        raise Exception(f"[Line {line_num}] Invalid instruction: {inst}")

    opcode = opcode_map[inst]

    # -------- R-TYPE --------
    if inst in ["ADD", "SUB", "AND", "OR", "NOR", "SLT"]:
        if len(parts) != 4:
            raise Exception(f"[Line {line_num}] Wrong format for {inst}")

        rd = reg_to_bin(parts[1])
        rs = reg_to_bin(parts[2])
        rt = reg_to_bin(parts[3])

        return opcode + rs + rt + "000000" + rd

    # -------- SHIFT --------
    elif inst in ["SLL", "SRL"]:
        if len(parts) != 4:
            raise Exception(f"[Line {line_num}] Wrong format for {inst}")

        rd = reg_to_bin(parts[1])
        rs = reg_to_bin(parts[2])
        shamt = imm_to_bin(int(parts[3]))  # full 10-bit shift

        return opcode + rs + "0000" + shamt

    # -------- I-TYPE --------
    elif inst in ["ADDi", "LW", "SW"]:
        if len(parts) != 4:
            raise Exception(f"[Line {line_num}] Wrong format for {inst}")

        rt = reg_to_bin(parts[1])
        rs = reg_to_bin(parts[2])
        imm = imm_to_bin(int(parts[3]))

        return opcode + rs + rt + imm

    # -------- BRANCH --------
    elif inst in ["BEQ", "BNE"]:
        if len(parts) != 4:
            raise Exception(f"[Line {line_num}] Wrong format for {inst}")

        rs = reg_to_bin(parts[1])
        rt = reg_to_bin(parts[2])
        imm = imm_to_bin(int(parts[3]))

        return opcode + rs + rt + imm

    # -------- JUMP --------
    elif inst == "JMP":
        if len(parts) != 2:
            raise Exception(f"[Line {line_num}] Wrong format for JMP")

        addr = addr_to_bin(int(parts[1]))
        return opcode + addr

    # -------- NOP --------
    elif inst == "NOP":
        return opcode + "0" * 18


# ---------- BINARY → HEX ----------
def bin_to_hex(bin_str):
    # pad to 24 bits for clean hex (Logisim friendly)
    bin_str = bin_str.zfill(24)
    return ''.join(format(int(bin_str[i:i+4], 2), 'X') for i in range(0, 24, 4))


# ---------- MAIN ----------
def main():
    input_file = "input.txt"
    output_file = "output.txt"

    with open(input_file, "r") as f, open(output_file, "w") as out:
        out.write("v2.0 raw\n")

        for line_num, line in enumerate(f, start=1):
            line = line.strip()

            if line == "" or line.startswith("#"):
                continue

            try:
                binary = assemble(line, line_num)

                if binary:
                    print(f"{line} -> {binary}")
                    out.write(bin_to_hex(binary) + "\n")

            except Exception as e:
                print(e)

    print("\nAssembly complete → output.txt ready")


# ---------- RUN ----------
if __name__ == "__main__":
    main()