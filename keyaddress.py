import re

FILE_IN, FILE_OUT = "moved_out.txt", "moved_out_fixed.txt"
KW = re.compile(r'@p(\w+)\s*=\s*"([^"]*)"')


def rectype(line):
    m = re.search(r'@pRECTYPE\s*=\s*"([^"]*)"', line, re.I)
    return m.group(1).upper() if m else None


def set_kw(line, name, value):
    """Set @p<name>="value", replacing it if present, else appending it."""
    pat = re.compile(rf'(@p{name}\s*=\s*")[^"]*(")', re.I)
    if pat.search(line):
        return pat.sub(rf'\g<1>{value}\g<2>', line)
    return line.rstrip("\r\n") + f',@p{name}="{value}"\n'


with open(FILE_IN) as f:
    lines = f.readlines()

out, sbsb_id, has_sbad = [], None, True


def check_prev():
    if sbsb_id and not has_sbad:
        print(f"SBSB {sbsb_id}: no SBAD record, add one")


for ln in lines:
    rt = rectype(ln)
    if rt == "SBSB":
        check_prev()
        m = re.search(r'@pSBSB_ID\s*=\s*"([^"]*)"', ln, re.I)
        sbsb_id, has_sbad = (m.group(1) if m else "?"), False
        ln = set_kw(set_kw(ln, "SBAD_TYPE_HOME", "H"), "SBAD_TYPE_MAIL", "H")
    elif rt == "MEME":
        ln = set_kw(set_kw(ln, "SBAD_TYPE_HOME", "H"), "SBAD_TYPE_MAIL", "H")
    elif rt == "SBAD":
        has_sbad = True
        ln = set_kw(ln, "SBAD_TYPE", "H")
    out.append(ln)

check_prev()

with open(FILE_OUT, "w") as f:
    f.writelines(out)
print(f"Wrote {FILE_OUT}")