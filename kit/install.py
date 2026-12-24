"""Tales of Hearts R for Project Nativ: builds a playable folder from the player's own files.
TalesOfHeartsR-Setup.exe runs this script using the Python bundled with Project Nativ.

    <Nativ>\\python\\python.exe kit\\install.py --nativ <Project Nativ folder> --game <PCSE00429 folder>
        --pup <PSP2UPDAT.PUP> [--license <work.bin or .rif>] --dest <install folder> [--keep] [--force]

The install folder gets TalesOfHeartsR.exe (opened directly: it finds everything beside it), SDL3.dll, the memory images,
fs\\app0 (the decrypted game) and fs\\savedata0 (saves), settings.ini, textures\\, logs\\ and tools\\. The build happens
in <dest>\\_build and is deleted at the end, unless --keep (then running the setup again only rebuilds what changed).
Saves and settings already in the install folder are kept.
Lines starting with "[n/7]" are the steps (the setup window shows them as its status).
"""
import argparse, os, shutil, subprocess, sys, time
from pathlib import Path

STEPS = 7


def step(n, text):
    print(f"[{n}/{STEPS}] {text}", flush=True)


def fail(text):
    print(f"ERROR: {text}", flush=True)
    sys.exit(1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--nativ", required=True); ap.add_argument("--game", required=True); ap.add_argument("--pup", default="")
    ap.add_argument("--license", default=""); ap.add_argument("--dest", required=True)
    ap.add_argument("--keep", action="store_true"); ap.add_argument("--force", action="store_true")
    a = ap.parse_args()
    home, game, dest = Path(a.nativ).resolve(), Path(a.game).resolve(), Path(a.dest).resolve()
    pup = Path(a.pup).resolve() if a.pup else None
    lic = Path(a.license).resolve() if a.license else None
    work = dest / "_build"
    # every kit script finds the work folder and the library from these
    env = os.environ.copy()
    env.update({"TALES_WORK": str(work), "ATIV_DUMP": str(work / "library"), "ATIV_PREFS": str(work / "settings"),
                "ATIV_WIN_TOOLCHAIN": str(home / "toolchain"), "NATIV_EXPERIMENTAL_SAS": "1", "NATIV_EXPERIMENTAL_PGF": "1",
                "PYTHONUTF8": "1", "PYTHONUNBUFFERED": "1", "TEMP": str(work / "temp"), "TMP": str(work / "temp")})
    os.environ.update(env)
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import kitpaths as K
    py = str(home / "python" / "python.exe") if (home / "python" / "python.exe").exists() else sys.executable
    t0 = time.time()

    def run(argv, cwd=None):
        r = subprocess.run([py, "-u"] + [str(x) for x in argv], cwd=cwd, env=env)
        if r.returncode: fail(f"{Path(str(argv[0])).name} {' '.join(str(x) for x in argv[1:2])} stopped (code {r.returncode}): see the messages above")

    step(1, "Checking the files")
    if not (game / "eboot.bin").is_file(): fail(f"no eboot.bin in {game}: choose the game's folder (PCSE00429)")
    if not (game / "sce_sys" / "param.sfo").is_file(): fail(f"no sce_sys\\param.sfo in {game}")
    if lic and not lic.is_file(): fail(f"licence file not found: {lic}")
    try:
        dest.mkdir(parents=True, exist_ok=True); (work / "temp").mkdir(parents=True, exist_ok=True)
    except OSError as e:
        fail(f"can't create the install folder {dest}: {e}")
    free = shutil.disk_usage(dest).free / (1 << 30)
    print(f"  install folder {dest} ({free:.0f} GB free)", flush=True)
    if free < 8: print("  warning: the build needs about 8 GB while it runs", flush=True)

    step(2, "Copying Project Nativ's tools and the kit's changes")
    run([K.KITDIR / "setup_nativ.py", home] + (["--force"] if a.force else []))

    step(3, "Decrypting the Vita firmware")
    fw = K.LIB / "firmware"
    if any(fw.glob("*/os0/us/libgxm_es4.suprx.elf")): print("  already done", flush=True)
    else:
        if not pup or not pup.is_file(): fail("choose the firmware update file (PSP2UPDAT.PUP, 3.74)")
        run([K.NATIV / "pipeline" / "vitarecomp.py", "firmware", pup], cwd=K.NATIV)

    step(4, "Decrypting, analyzing and recompiling the game, then building it (the longest step)")
    if (K.RECOMP / "game.img").exists():
        print("  already added: bringing its build up to date", flush=True)
        run([K.NATIV / "pipeline" / "vitarecomp.py", "ready", K.TITLE], cwd=K.NATIV)
    else:
        run([K.NATIV / "pipeline" / "vitarecomp.py", "add", game] + (["--license", lic] if lic else []), cwd=K.NATIV)
    if not list(K.RECOMP.glob("obj_win*/game.o")): fail("the game was not built: see the messages above")

    step(5, "Making the 60 and 120 FPS code")
    run([K.KITDIR / "prepare_60fps.py"], cwd=K.KITDIR)

    step(6, "Building TalesOfHeartsR.exe (60 and 120 FPS)")
    run([K.KITDIR / "build_host.py"], cwd=K.KITDIR)

    step(7, "Putting the game together in the install folder")
    files = ["TalesOfHeartsR.exe", "SDL3.dll", "game60.img"] + [m + ".img" for m in K.MODULES]
    for f in files:
        if not (K.RECOMP / f).exists(): fail(f"{f} was not made")
        shutil.copyfile(K.RECOMP / f, dest / f)
    for d in ("fs/savedata0", "logs", "textures/import/PCSE00429", "textures/export", "tools"): (dest / d).mkdir(parents=True, exist_ok=True)
    app0, src = dest / "fs" / "app0", K.GAME / "app0"
    if os.path.lexists(app0):   # (a link from a kept build, or the game from an earlier install: replaced)
        if os.path.islink(app0) or (hasattr(os.path, "isjunction") and os.path.isjunction(app0)): os.unlink(app0) if os.path.islink(app0) else os.rmdir(app0)
        elif src.is_dir(): shutil.rmtree(app0)
    if not os.path.lexists(app0):
        if a.keep:   # the build keeps its copy: the install folder links to it
            import _winapi
            _winapi.CreateJunction(str(src), str(app0))
        else:
            shutil.move(str(src), str(app0))
    for t in (K.KITDIR / "game").rglob("*"):
        if t.is_file():
            o = dest / t.relative_to(K.KITDIR / "game"); o.parent.mkdir(parents=True, exist_ok=True); shutil.copyfile(t, o)
    if not a.keep:
        print("  removing the build files", flush=True)
        link = K.RECOMP / "fs" / "app0"   # (the pipeline's link to the game, now moved: removed first, never followed)
        if os.path.lexists(link):
            try: os.unlink(link)
            except OSError: os.rmdir(link)
        shutil.rmtree(work, ignore_errors=True)
    m, s = divmod(int(time.time() - t0), 60)
    print(f"DONE: {dest / 'TalesOfHeartsR.exe'} ({m} min {s} s)", flush=True)


if __name__ == "__main__":
    main()
