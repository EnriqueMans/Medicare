import re

FILE_IN, FILE_OUT = "moved_out.txt", "moved_out_fixed.txt"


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

out, sbsb_id, sbad_count, dropped = [], None, 0, 0
no_sbad = []


def close_block():
    if sbsb_id and sbad_count == 0:
        no_sbad.append(sbsb_id)


for ln in lines:
    rt = rectype(ln)
    if rt == "SBSB":
        close_block()
        m = re.search(r'@pSBSB_ID\s*=\s*"([^"]*)"', ln, re.I)
        sbsb_id, sbad_count = (m.group(1) if m else "?"), 0
        ln = set_kw(set_kw(ln, "SBAD_TYPE_HOME", "H"), "SBAD_TYPE_MAIL", "H")
    elif rt == "MEME":
        ln = set_kw(set_kw(ln, "SBAD_TYPE_HOME", "H"), "SBAD_TYPE_MAIL", "H")
    elif rt == "SBAD":
        sbad_count += 1
        if sbad_count > 1:          # keep first address only
            dropped += 1
            continue
        ln = set_kw(ln, "SBAD_TYPE", "H")
    out.append(ln)

close_block()

with open(FILE_OUT, "w") as f:
    f.writelines(out)

print(f"Wrote {FILE_OUT}; extra SBAD records dropped: {dropped}")
if no_sbad:
    print("Subscribers with NO SBAD (will still fail):", ", ".join(no_sbad))