"""The vendored Recomp Achievements SDK, with RetroAchievements disabled."""
from pathlib import Path


def build_inputs(root):
    sdk = Path(root) / "third_party" / "recomp-achievements"
    rc = sdk / "third_party" / "rcheevos"
    cjson = sdk / "third_party" / "cjson"
    flags = ["-DRC_DISABLE_LUA", *["-I" + str(d) for d in
                                (sdk / "include", rc / "include", rc / "src", cjson)]]
    sources = [sdk / "src" / "rl_achievements.c", sdk / "src" / "rl_ra.c", cjson / "cJSON.c"]
    for directory in (rc / "src" / "runtime", rc / "src" / "util"):
        sources.extend(sorted(directory.glob("*.c")))
    return flags, sources
