import re
import shutil

# ---- EDIT THESE ----
SBSB_IDS = ["750339878", "750339879", "750339880"]   # subscribers to move
INPUT_FILE = "mms_input.txt"
OUTPUT_FILE = "moved_out.txt"
# --------------------

RECTYPE_RE = re.compile(r'@pRECTYPE\s*=\s*"([^"]*)"', re.I)
SBSB_ID_RE = re.compile(r'@pSBSB_ID\s*=\s*"([^"]*)"', re.I)


def split_groups(lines):
    """Yield (sbsb_id, [lines]) per subscriber block (SBSB through the line
    before the next SBSB). An SMSR search record stays with the SBSB after it."""
    group, sbsb_id, pending = None, None, []
    for line in lines:
        m = RECTYPE_RE.search(line)
        rectype = m.group(1).upper() if m else None

        if rectype == "SMSR":
            if group is not None:
                yield sbsb_id, group
                group, sbsb_id = None, None
            pending.append(line)
        elif rectype == "SBSB":
            if group is not None:
                yield sbsb_id, group
            id_match = SBSB_ID_RE.search(line)
            sbsb_id = id_match.group(1).strip() if id_match else None
            group = pending + [line]
            pending = []
        else:
            if group is not None:
                group.append(line)
            else:
                pending.append(line)
    if pending and group is None:
        yield None, pending
    if group is not None:
        yield sbsb_id, group


def move_members(input_file, sbsb_ids, output_file):
    wanted = {str(i).strip() for i in sbsb_ids}
    found, moved, kept = set(), [], []

    with open(input_file) as f:
        lines = f.readlines()

    for sbsb_id, group in split_groups(lines):
        if sbsb_id in wanted:
            moved.extend(group)
            found.add(sbsb_id)
        else:
            kept.extend(group)

    if not moved:
        print("No matching SBSB IDs found. Nothing changed.")
        return

    shutil.copy2(input_file, input_file + ".bak")      # backup first
    with open(output_file, "w") as f:
        f.writelines(moved)
    with open(input_file, "w") as f:
        f.writelines(kept)

    print(f"Moved {len(found)} of {len(wanted)} subscribers ({len(moved)} lines) -> {output_file}")
    print(f"Original rewritten with {len(kept)} lines; backup: {input_file}.bak")
    missing = wanted - found
    if missing:
        print("IDs not found:", ", ".join(sorted(missing)))


if __name__ == "__main__":
    move_members(INPUT_FILE, SBSB_IDS, OUTPUT_FILE)