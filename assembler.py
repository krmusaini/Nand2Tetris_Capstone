import sys
from pathlib import Path

# Predefined symbols
SYMBOLS = {
    "SP": 0, "LCL": 1, "ARG": 2, "THIS": 3, "THAT": 4,
    "SCREEN": 16384, "KBD": 24576
}

for i in range(16):
    SYMBOLS[f"R{i}"] = i

# Hack computation codes
COMP = {
    "0": "0101010", "1": "0111111", "-1": "0111010",
    "D": "0001100", "A": "0110000", "!D": "0001101",
    "!A": "0110001", "-D": "0001111", "-A": "0110011",
    "D+1": "0011111", "A+1": "0110111",
    "D-1": "0001110", "A-1": "0110010",
    "D+A": "0000010", "D-A": "0010011",
    "A-D": "0000111", "D&A": "0000000",
    "D|A": "0010101",
    "M": "1110000", "!M": "1110001", "-M": "1110011",
    "M+1": "1110111", "M-1": "1110010",
    "D+M": "1000010", "D-M": "1010011",
    "M-D": "1000111", "D&M": "1000000",
    "D|M": "1010101"
}

DEST = {
    "": "000", "M": "001", "D": "010", "MD": "011",
    "A": "100", "AM": "101", "AD": "110", "AMD": "111"
}

JUMP = {
    "": "000", "JGT": "001", "JEQ": "010", "JGE": "011",
    "JLT": "100", "JNE": "101", "JLE": "110", "JMP": "111"
}


def clean_lines(filename):
    """Remove comments and blank lines."""
    lines = []

    with open(filename, "r") as file:
        for line in file:
            line = line.split("//")[0].strip()
            if line:
                lines.append(line)

    return lines


def first_pass(lines):
    """Find labels and assign their ROM addresses."""
    rom_address = 0
    labels = {}

    for line in lines:
        if line.startswith("(") and line.endswith(")"):
            label = line[1:-1]

            if label in labels:
                raise ValueError(f"Duplicate label: {label}")

            labels[label] = rom_address
        else:
            rom_address += 1

    return labels


def second_pass(lines, labels):
    """Translate assembly instructions into binary."""
    symbols = SYMBOLS.copy()
    symbols.update(labels)

    variable_address = 16
    machine_code = []

    for line in lines:

        if line.startswith("(") and line.endswith(")"):
            continue

        # A-instruction
        if line.startswith("@"):
            value = line[1:]

            if value.isdigit():
                address = int(value)
            else:
                if value not in symbols:
                    symbols[value] = variable_address
                    variable_address += 1

                address = symbols[value]

            if not 0 <= address <= 32767:
                raise ValueError(f"Invalid A-instruction address: {address}")

            machine_code.append(format(address, "016b"))

        # C-instruction
        else:
            dest = ""
            jump = ""

            if "=" in line:
                dest, line = line.split("=", 1)

            if ";" in line:
                comp, jump = line.split(";", 1)
            else:
                comp = line

            comp = comp.strip()
            dest = dest.strip()
            jump = jump.strip()

            if comp not in COMP:
                raise ValueError(f"Invalid computation: {comp}")

            if dest not in DEST:
                raise ValueError(f"Invalid destination: {dest}")

            if jump not in JUMP:
                raise ValueError(f"Invalid jump: {jump}")

            binary = "111" + COMP[comp] + DEST[dest] + JUMP[jump]
            machine_code.append(binary)

    return machine_code, symbols


def assemble(filename):
    filename = Path(filename)

    lines = clean_lines(filename)

    labels = first_pass(lines)

    machine_code, all_symbols = second_pass(lines, labels)

    output_file = filename.with_suffix(".hack")

    with open(output_file, "w") as file:
        file.write("\n".join(machine_code) + "\n")

    # K = 18, so 18 % 3 = 0:
    # Save all user-defined labels and variables.
    symbols_file = filename.parent / "symbols.txt"

    user_symbols = {}

    for name, address in labels.items():
        user_symbols[name] = address

    for name, address in all_symbols.items():
        if name not in SYMBOLS and name not in user_symbols:
            user_symbols[name] = address

    with open(symbols_file, "w") as file:
        for name, address in sorted(user_symbols.items()):
            file.write(f"{name} = {address}\n")

    print(f"Assembly successful: {output_file}")
    print(f"Instructions generated: {len(machine_code)}")
    print(f"Symbol table saved: {symbols_file}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python assembler.py <filename.asm>")
    else:
        try:
            assemble(sys.argv[1])
        except Exception as error:
            print(f"Assembly error: {error}")
