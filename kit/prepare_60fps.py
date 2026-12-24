"""The 60 FPS copy of the game's code: the 60 FPS patch (kit/PCSE00429_60fps.txt) applied to the player's decrypted
eboot.bin, then analyzed and recompiled like the original (Nativ's recompiler). The 120 FPS patch is recompiled the
same way into build/rate120, and the functions it changes are added to the 60 FPS code with a switch (dual_fps.py).

    python kit/prepare_60fps.py

Reads library/decrypted/PCSE00429 (made by "vitarecomp add"); writes build/rate: patched.elf, patched.json,
game60.img (the patched memory image) and game60*.c (the generated C). Checks that only the patch's bytes changed.
Skipped when its outputs are newer than the patches and the eboot.bin.
"""
import glob, hashlib, json, os, re, struct, subprocess, sys
from pathlib import Path
from kitpaths import NATIV, LIB, GAME, RATE, RATE120, PATCH60, PATCH120, ELF_SHA256, MODULES as MODS
from dual_fps import merge

ELF = GAME / "elf" / "eboot.bin.elf"


def modelf(m):   # where the pipeline finds a module (vitarecomp.py Game.modelf): the game's own, then the firmware's, newest first
    cands = [GAME / "elf" / f"{m}.suprx.elf"]
    for sub in ("os0/us", "vs0/sys/external"):
        cands += sorted((Path(p) for p in (LIB / "firmware").glob(f"*/{sub}/{m}.suprx.elf")), reverse=True)
    for f in cands:
        if f.is_file(): return f
    sys.exit(f"module {m} not found (firmware not added? run the setup again)")


def run(rate, script, *args):
    subprocess.run([sys.executable, str(NATIV / "recompiler" / f"{script}.py"), *map(str, args)], check=True, cwd=rate)


def guard_clear_data(rate):
    """US 1.00 only. Skip unmapped records before changing any party member.

    The type-2 path skips the signed lookup check at 81155ff0. A missing
    mapping then hits BKPT at 81156068 followed by a permanent sleep loop.
    Use the original next-record branch, without changing the save on disk.
    """
    label = b"L_81156006:"
    matches = [p for p in rate.glob("game60_part[0-9]*.c") if label in p.read_bytes()]
    if len(matches) != 1:
        sys.exit("Unexpected clear-data function in generated code")
    src = matches[0]
    code = src.read_bytes()
    if code.count(label) != 1 or b"L_811560c2:" not in code or b"UNIMPL(c, 0x81156068u)" not in code:
        sys.exit("Unexpected clear-data loop in generated code")
    guard = b"""
    {
        uint32_t id = (uint32_t)(int16_t)RD16(gr7 + gr9);
        uint32_t index = id - RD16(gr6 + 20);
        if (id == 0x3c1u && index == 0x51u && RD16(0x812943dau + 2u * index) == 0xffffu) {
            fprintf(stderr, "    clear data: skipped unmapped record %#x at index %u\\n", id, gr8);
            goto L_811560c2;
        }
    }
"""
    src.write_bytes(b"#include <stdio.h>\n" + code.replace(label, label + guard))


def recompile(rate, patch, label):
    rate.mkdir(parents=True, exist_ok=True)
    for old in rate.glob("game60_part*.c"): old.unlink()
    elf = bytearray(ELF.read_bytes())
    if hashlib.sha256(elf).hexdigest() != ELF_SHA256: sys.exit("this eboot.bin is not Tales of Hearts R US 1.00 (PCSE00429): the 60 FPS patch is for that version only")
    seg, off, addr, _, size = struct.unpack_from("<5I", elf, 52)
    assert seg == 1 and addr == 0x81000000
    edits = {}
    for line in patch.read_text(encoding="utf-8-sig").splitlines():
        line = line.partition("#")[0].strip()
        if not line: continue
        pos, code = line.split(None, 1)
        assert pos.startswith("0:0x"), line
        p = int(pos[2:], 16); data = bytes.fromhex(code)
        assert 0 <= p and p + len(data) <= size, line
        for i, b in enumerate(data): edits[p + i] = b
        elf[off + p:off + p + len(data)] = data
    print(f"  {label} FPS patch: {len(edits)} bytes", flush=True)
    (rate / "patched.elf").write_bytes(elf)
    links = []
    for i, m in enumerate(MODS): links += ["--link", f"{modelf(m)}@{0x88000000 + i * 0x1000000:#x}"]
    run(rate, "analyze", "patched.elf", "patched.json", *links)
    j = json.loads((rate / "patched.json").read_bytes())
    data = bytes.fromhex(j["blocks"][0]["bytes"])
    bad = [hex(p) for p, b in edits.items() if data[p] != b]
    if bad: sys.exit(f"patched bytes missing from the analysis: {bad[:10]}")
    orig = json.loads((GAME / "analysis" / "eboot.data.json").read_bytes())
    base = bytearray.fromhex(orig["blocks"][0]["bytes"])
    for k, v in edits.items(): base[k] = v
    if data != bytes(base) or j["blocks"][1:] != orig["blocks"][1:]: sys.exit("the patched memory differs from the original outside the patch")
    print("  memory matches the original outside the patch", flush=True)
    run(rate, "mkimage", "patched.json", "game60.img", "patched.elf")
    run(rate, "recomp", "patched.json", "game60.c", "--split", "16")
    guard_clear_data(rate)


def main():
    RATE.mkdir(parents=True, exist_ok=True)
    stamp = RATE / ".dual-fps-v1"
    outs = [RATE / "game60.img", RATE / "game60.c", RATE / "game60_part_fps.c", stamp]
    inputs = [PATCH60, PATCH120, ELF, Path(__file__), Path(__file__).with_name("dual_fps.py")]
    if not sys.platform.startswith("linux") and all(o.exists() for o in outs) and min(o.stat().st_mtime for o in outs) > max(p.stat().st_mtime for p in inputs):
        print("  60 and 120 FPS code up to date"); return
    stamp.unlink(missing_ok=True)
    recompile(RATE, PATCH60, 60)
    recompile(RATE120, PATCH120, 120)
    merge(RATE, RATE120)
    stamp.touch()


if __name__ == "__main__":
    main()
