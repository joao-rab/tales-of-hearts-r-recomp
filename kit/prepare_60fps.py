"""The 60 FPS copy of the game's code: the 60 FPS patch (kit/PCSE00429_60fps.txt) applied to the player's decrypted
eboot.bin, then analyzed and recompiled like the original (Nativ's recompiler).

    python kit/prepare_60fps.py

Reads library/decrypted/PCSE00429 (made by "vitarecomp add"); writes build/rate: patched.elf, patched.json,
game60.img (the patched memory image) and game60*.c (the generated C). Checks that only the patch's bytes changed.
Skipped when its outputs are newer than the patch and the eboot.bin.
"""
import glob, hashlib, json, os, re, struct, subprocess, sys
from pathlib import Path
from kitpaths import NATIV, LIB, GAME, RATE, PATCH60, ELF_SHA256, MODULES as MODS

ELF = GAME / "elf" / "eboot.bin.elf"


def modelf(m):   # where the pipeline finds a module (vitarecomp.py Game.modelf): the game's own, then the firmware's, newest first
    cands = [GAME / "elf" / f"{m}.suprx.elf"]
    for sub in ("os0/us", "vs0/sys/external"):
        cands += sorted((Path(p) for p in (LIB / "firmware").glob(f"*/{sub}/{m}.suprx.elf")), reverse=True)
    for f in cands:
        if f.is_file(): return f
    sys.exit(f"module {m} not found (firmware not added? run the setup again)")


def run(script, *args):
    subprocess.run([sys.executable, str(NATIV / "recompiler" / f"{script}.py"), *map(str, args)], check=True, cwd=RATE)


def guard_clear_data():
    """US 1.00 only. Skip unmapped records before changing any party member.

    The type-2 path skips the signed lookup check at 81155ff0. A missing
    mapping then hits BKPT at 81156068 followed by a permanent sleep loop.
    Use the original next-record branch, without changing the save on disk.
    """
    label = b"L_81156006:"
    matches = [p for p in RATE.glob("game60_part*.c") if label in p.read_bytes()]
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


def main():
    RATE.mkdir(parents=True, exist_ok=True)
    stamp = RATE / ".clear-data-v1"
    outs = [RATE / "game60.img", RATE / "game60.c", stamp]
    if not sys.platform.startswith("linux") and all(o.exists() and o.stat().st_mtime > max(PATCH60.stat().st_mtime, ELF.stat().st_mtime, Path(__file__).stat().st_mtime) for o in outs):
        print("  60 FPS code up to date"); return
    stamp.unlink(missing_ok=True)
    elf = bytearray(ELF.read_bytes())
    if hashlib.sha256(elf).hexdigest() != ELF_SHA256: sys.exit("this eboot.bin is not Tales of Hearts R US 1.00 (PCSE00429): the 60 FPS patch is for that version only")
    seg, off, addr, _, size = struct.unpack_from("<5I", elf, 52)
    assert seg == 1 and addr == 0x81000000
    edits = {}
    for line in PATCH60.read_text(encoding="utf-8-sig").splitlines():
        line = line.partition("#")[0].strip()
        if not line: continue
        pos, code = line.split(None, 1)
        assert pos.startswith("0:0x"), line
        p = int(pos[2:], 16); data = bytes.fromhex(code)
        assert 0 <= p and p + len(data) <= size, line
        for i, b in enumerate(data): edits[p + i] = b
        elf[off + p:off + p + len(data)] = data
    print(f"  60 FPS patch: {len(edits)} bytes", flush=True)
    (RATE / "patched.elf").write_bytes(elf)
    links = []
    for i, m in enumerate(MODS): links += ["--link", f"{modelf(m)}@{0x88000000 + i * 0x1000000:#x}"]
    run("analyze", "patched.elf", "patched.json", *links)
    j = json.loads((RATE / "patched.json").read_bytes())
    data = bytes.fromhex(j["blocks"][0]["bytes"])
    bad = [hex(p) for p, b in edits.items() if data[p] != b]
    if bad: sys.exit(f"patched bytes missing from the analysis: {bad[:10]}")
    orig = json.loads((GAME / "analysis" / "eboot.data.json").read_bytes())
    base = bytearray.fromhex(orig["blocks"][0]["bytes"])
    for k, v in edits.items(): base[k] = v
    if data != bytes(base) or j["blocks"][1:] != orig["blocks"][1:]: sys.exit("the patched memory differs from the original outside the patch")
    print("  memory matches the original outside the patch", flush=True)
    run("mkimage", "patched.json", "game60.img", "patched.elf")
    run("recomp", "patched.json", "game60.c", "--split", "16")
    guard_clear_data()
    stamp.touch()


if __name__ == "__main__":
    main()
