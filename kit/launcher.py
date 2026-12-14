"""RecompLauncher-only build driver. Never ship the contents of RECOMPLAUNCHER_DATA."""
import argparse
import hashlib
import os
from pathlib import Path
import shutil
import subprocess
import sys

KIT = Path(__file__).resolve().parent
sys.path.insert(0, str(KIT))
from kitpaths import TITLE, MODULES
from setup_nativ import check

WINDOWS = os.name == "nt"
ENGINE = "install.py" if WINDOWS else "linux_build.py"
PROGRAM = "TalesOfHeartsR" + (".exe" if WINDOWS else "")
FILES = [PROGRAM, "game60.img", "fs/app0/eboot.bin", *(m + ".img" for m in MODULES)]
if WINDOWS:
    FILES.append("SDL3.dll")


def wrong(name, message):
    raise SystemExit(f"wrong-input {name} {message}")


def fingerprint(game):
    # Include translated assets, not just the executable. Don't hash the whole game on updates.
    digest = hashlib.sha256()
    for p in sorted(game.rglob("*")):
        if p.is_symlink() or getattr(p, "is_junction", lambda: False)():
            wrong("game", "Choose a game dump without links.")
        if p.is_file():
            st = p.stat()
            digest.update(f"{p.relative_to(game)}:{st.st_size}:{st.st_mtime_ns}\n".encode())
            if p.name in ("eboot.bin", "param.sfo"):
                digest.update(p.read_bytes())
    return digest.hexdigest()


def revision():
    h = hashlib.sha256(PROGRAM.encode())
    for p in sorted(KIT.rglob("*")):
        if p.is_file() and p.suffix in (".py", ".txt", ".c", ".cpp", ".h", ".toml") and "setup" not in p.relative_to(KIT).parts:
            h.update(p.relative_to(KIT).as_posix().encode())
            h.update(p.read_bytes())
    return h.hexdigest()


def build(a, game, stage):
    cmd = [sys.executable, "-B", "-u", KIT / ENGINE, "--nativ", a.nativ,
           "--game", game, "--pup", a.pup, "--dest", stage]
    if a.license:
        cmd.extend(["--license", a.license])
    failed_input = None
    with subprocess.Popen(cmd, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                          stderr=subprocess.STDOUT, encoding="utf-8", errors="replace") as proc:
        for line in proc.stdout:
            if ("eboot.bin:" in line and "klicensee" in line) or "wrong klicensee" in line:
                failed_input = ("license", "Select the matching work.bin or .rif, or use a decrypted dump.")
            if line.startswith("[") and line[2:5] == "/7]" and line[1].isdigit():
                print(f"progress {int(line[1])/8:.3f} {line[5:].strip()}", flush=True)
            print(line, end="", flush=True)
    if proc.returncode:
        if failed_input:
            wrong(*failed_input)
        raise SystemExit("Build failed. See the preceding Project Nativ messages.")


def prepare(a, data):
    dest = data / "game"
    cache = data / "cache"
    stage = cache / "build"
    kept = dest / "source"
    marker = dest / ".ready"
    for p in (dest, cache, stage, kept, dest / "fs", dest / "fs/app0"):
        if p.resolve() != p:
            raise SystemExit("Unexpected link in the build directory.")
    game = a.game.resolve() if a.game else kept
    if not a.game and not kept.is_dir():
        wrong("game", "Choose the original game folder for the first build.")
    if a.game and (game == data or game in data.parents or data in game.parents):
        wrong("game", "Choose the original folder outside recompdata.")
    if not (game / "eboot.bin").is_file() or not (game / "sce_sys/param.sfo").is_file():
        wrong("game", "Select the US PCSE00429 folder containing eboot.bin and sce_sys/param.sfo.")
    print("progress 0.01 Checking the game folder", flush=True)
    version = revision()
    stamp = version + ":" + fingerprint(game)
    if (marker.is_file() and marker.read_text() == stamp and kept.is_dir()
            and all((dest / f).is_file() for f in FILES)):
        print("progress 1 Already built")
        return
    problem = check(a.nativ)
    if problem:
        wrong("nativ", problem)
    if not a.pup or not a.pup.is_file():
        wrong("firmware", "Choose the PS Vita 3.74 firmware update.")
    with a.pup.open("rb") as stream:
        if stream.read(5) != b"SCEUF":
            wrong("firmware", "Expected a PS Vita firmware PUP.")
    if a.license and (not a.license.is_file() or a.license.suffix.lower() not in (".bin", ".rif")):
        wrong("license", "Choose your matching work.bin or .rif.")
    if (game / "sce_pfs").exists() and not a.license:
        wrong("license", "This copy needs a matching work.bin or .rif.")
    info = subprocess.run([sys.executable, "-B", a.nativ / "pipeline/packs.py", "info", game],
                          capture_output=True, text=True)
    if info.returncode or info.stdout.split()[:3] != ["game", TITLE, "1.00"]:
        wrong("game", "Expected Tales of Hearts R US (PCSE00429), version 1.00.")
    dest.mkdir(exist_ok=True)
    cache.mkdir(exist_ok=True)
    marker.unlink(missing_ok=True)
    # A cancelled build never owns the player's saves, settings, logs or texture packs.
    if stage.exists():
        shutil.rmtree(stage)
    build(a, game, stage)
    if not all((stage / f).is_file() for f in FILES):
        raise SystemExit("Incomplete build. Run setup again.")
    if a.game:
        print("progress 0.95 Keeping the game folder for updates", flush=True)
        shutil.copytree(game, stage / "source", copy_function=shutil.copy2)
    for name in ("fs/savedata0", "textures/import/" + TITLE, "textures/export", "logs"):
        (dest / name).mkdir(parents=True, exist_ok=True)
    for name in [*FILES, "libSDL3.so.0"]:
        if "/" not in name and (stage / name).is_file():
            (stage / name).replace(dest / name)
    for name in ["fs/app0"] + (["source"] if a.game else []):
        if (dest / name).exists():
            shutil.rmtree(dest / name)
        (stage / name).rename(dest / name)
    shutil.rmtree(stage)
    tmp = cache / "ready.tmp"
    tmp.write_text(version + ":" + fingerprint(kept))
    tmp.replace(marker)
    print("progress 1 Ready to play")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--prepare", required=True, action="store_true")
    for key in ("game", "nativ", "license", "pup"):
        parser.add_argument("--" + key, type=Path, required=key == "nativ")
    args = parser.parse_args()
    if not os.getenv("RECOMPLAUNCHER_DATA"):
        sys.exit("Missing RECOMPLAUNCHER_DATA.")
    os.environ.update(PYTHONUTF8="1", PYTHONIOENCODING="utf-8", PYTHONDONTWRITEBYTECODE="1")
    try:
        data = Path(os.environ["RECOMPLAUNCHER_DATA"]).resolve(strict=True)
        os.environ.update(XDG_CACHE_HOME=str(data / "cache"), PIP_DISABLE_PIP_VERSION_CHECK="1")
        prepare(args, data)
    except OSError as exc:
        sys.exit(f"Setup failed: {exc}")
