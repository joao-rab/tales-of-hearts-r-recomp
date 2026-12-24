"""Where the kit keeps everything (every kit script imports this).

The kit's own files are in kit/ (this folder). The build happens in a work folder, TALES_WORK (the setup puts it in the
install folder's _build; without it, _build beside kit/):

    <work>/nativ/      the kit's own copy of Project Nativ's tools (setup_nativ.py), with the kit's changes laid over it
    <work>/library/    the player's library: firmware, the decrypted game, its analysis and generated code (ATIV_DUMP)
    <work>/build/      the 60 FPS code (rate/) and the 60 FPS host objects (merged/)

Nothing here is the game's: everything under the work folder is made on the player's machine from their own copy.
"""
import os
from pathlib import Path

KITDIR = Path(__file__).resolve().parent
WORK = Path(os.environ.get("TALES_WORK") or KITDIR.parent / "_build")
NATIV = WORK / "nativ"
LIB = Path(os.environ.get("ATIV_DUMP") or WORK / "library")
TITLE = "PCSE00429"
GAME = LIB / "decrypted" / TITLE
RECOMP = GAME / "recomp"
BUILD = WORK / "build"
RATE = BUILD / "rate"
MERGED = BUILD / "merged"
EXE = RECOMP / "TalesOfHeartsR.exe"
PATCH60 = KITDIR / "PCSE00429_60fps.txt"
PATCH120 = KITDIR / "PCSE00429_120fps.txt"   # (the 60 FPS patch and, over it, the 120 FPS changes)
RATE120 = BUILD / "rate120"
ELF_SHA256 = "5c7a0c8148aa504aa31d19114c85a75edc79bd51f2e99b08e8c3176ab3d1f36b"   # the US 1.00 eboot.bin, decrypted
MODULES = ("libc", "libgxm_es4", "libgpu_es4", "libfios2", "libsas", "libpgf")   # (pack.toml's MODULES, in its order)
# what the program needs to play, built into it (runtime/core/main.c: RECOMP_BUILTIN_ENV, RECOMP_DEFAULT_ARGS): opened
# with no arguments it runs from its own folder. "%20" is a space.
PLAY_ENV = ("RECOMP_MODULES=" + ",".join(m + ".img" for m in MODULES) +
            " RECOMP_TITLE=PCSE00429 RECOMP_GAME_NAME=Tales%20of%20Hearts%20R RECOMP_FS=fs RECOMP_SETTINGS=settings.ini"
            " NATIV_STOP_TRACE=1 RECOMP_GPU_NO_READ_WATCH=1 RECOMP_FSR_SUPPORTED=1")
PLAY_ARGS = "game60.img 811866f8 100000000000"

def launch():
    return PLAY_ENV, PLAY_ARGS
