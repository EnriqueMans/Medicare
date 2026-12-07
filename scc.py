import re

FILE_IN, FILE_OUT = "moved_out_fixed.txt", "moved_out_scc.txt"
DEFAULT_EFF_DT = "01/01/2026"      # used when a subscriber has no "eff" below

# SBSB_ID -> state, county, billing group (eff date optional)
SCCC = {
    "750339878": {"mcst": "33", "mcct": "420", "bgbg_id": "ABC12345"},
    "750339879": {"mcst": "33", "mcct": "420", "bgbg_id": "ABC12345",
                  "eff": "02/01/2026"},
}


def rectype(line):
    m = re.search(r'@pRECTYPE\s*=\s*"([^"]*)"', line, re.I)
    return m.group(1).upper() if m else None


def get(line, name):
    m = re.search(rf'@p{name}\s*=\s*"([^"]*)"', line, re.I)
    return m.group(1).strip() if m else None


def build_memd(d):
    eff = d.get("eff", DEFAULT_EFF_DT)
    return (f'@pRECTYPE="MEMD",@pMEMD_EVENT_CD="SCCC",'
            f'@pMEMD_HCFA_EFF_DT="{eff}",'
            f'@pMEMD_MCTR_MCST="{d["mcst"]}",@pMEMD_MCTR_MCCT="{d["mcct"]}",'
            f'@pBGBG_ID="{d["bgbg_id"]}"\n')


with open(FILE_IN) as f:
    lines = f.readlines()

# pass 1: subscribers that already have an SCCC row (avoid duplicates)
has_sccc, cur = set(), None
for ln in lines:
    r = rectype(ln)
    if r == "SBSB":
        cur = get(ln, "SBSB_ID")
    elif r == "MEMD" and (get(ln, "MEMD_EVENT_CD") or "").upper() == "SCCC":
        has_sccc.add(cur)

# pass 2: insert an SCCC MEMD row after each MEME of a listed subscriber
out, cur, added, seen = [], None, 0, set()
for ln in lines:
    if not ln.endswith("\n"):
        ln += "\n"
    out.append(ln)
    r = rectype(ln)
    if r == "SBSB":
        cur = get(ln, "SBSB_ID")
        seen.add(cur)
    elif r == "MEME" and cur in SCCC and cur not in has_sccc:
        out.append(build_memd(SCCC[cur]))
        added += 1

with open(FILE_OUT, "w") as f:
    f.writelines(out)

print(f"Wrote {FILE_OUT}; MEMD SCCC rows added: {added}")
print("In list but not in file:", sorted(set(SCCC) - seen) or "none")
print("Already had SCCC (skipped):", sorted(has_sccc & set(SCCC)) or "none")
print("In file but not in list:", sorted(seen - set(SCCC)) or "none")