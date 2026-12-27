import os
import sys

HELP = (b"be-ogm-check <file>\n\n"
        b"Check one saved Belgian structured communication.\n"
        b"The digital form is 12 digits. The paper form is three plus signs, 3 digits, a slash, 4 digits, a slash, 5 digits, and three plus signs.\n"
        b"The last two digits are the remainder of the first 10 digits divided by 97, or 97 when the remainder is 0.\n"
        b"A match prints be-ogm-check and those 12 digits.\n")


def decide(raw):
    if len(raw) >= 65:
        return b"error too-large\n", 1
    if raw.endswith(b"\n"):
        raw = raw[:-1]
    if any(not (48 <= byte <= 57 or byte in (43, 47)) for byte in raw):
        return b"error bad-char\n", 1
    if len(raw) == 12 and all(48 <= byte <= 57 for byte in raw):
        digits = raw
    elif (len(raw) == 20 and raw[:3] == b"+++" and raw[6:7] == b"/"
          and raw[11:12] == b"/" and raw[17:] == b"+++"):
        digits = raw[3:6] + raw[7:11] + raw[12:17]
        if not all(48 <= byte <= 57 for byte in digits):
            return b"error bad-length\n", 1
    else:
        return b"error bad-length\n", 1
    remainder = int(digits[:10]) % 97
    expected = ("%02d" % (remainder or 97)).encode("ascii")
    if digits[10:] != expected:
        return b"error bad-check\n", 1
    return b"be-ogm-check " + digits + b"\n", 0


def main(argv=None):
    if argv is None:
        argv = sys.argv
    args = argv[1:]
    if len(args) == 1 and args[0] in ("-h", "--help"):
        sys.stdout.buffer.write(HELP)
        return 0
    if len(args) != 1 or (args[0].startswith("-") and args[0] != "-"):
        sys.stderr.buffer.write(b"usage: be-ogm-check <file>\n")
        return 2
    try:
        with open(args[0], "rb") as source:
            raw = source.read(65)
    except OSError:
        sys.stdout.buffer.write(b"error unreadable\n")
        return 1
    output, code = decide(raw)
    sys.stdout.buffer.write(output)
    return code


if __name__ == "__main__":
    sys.exit(main())
