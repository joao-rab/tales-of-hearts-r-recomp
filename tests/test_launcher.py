"""Synthetic build outputs only. No Vita or Nativ files needed."""
import argparse
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "kit"))
import launcher as driver


def fake_build(args, game, stage):
    for name in driver.FILES:
        f = stage / name
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_bytes(b"generated")


class Launcher(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        base = Path(tmp.name).resolve()
        self.data = base / "launcher data"
        self.data.mkdir()
        game = base / "Game files"
        (game / "sce_sys").mkdir(parents=True)
        (game / "sce_sys/param.sfo").touch()
        (game / "eboot.bin").write_bytes(b"sample")
        pup = base / "test.pup"
        pup.write_bytes(b"SCEUF")
        self.args = argparse.Namespace(nativ=base, game=game, license=None, pup=pup)

    @patch.object(driver, "check", return_value=None)
    @patch.object(driver.subprocess, "run")
    @patch.object(driver, "build", side_effect=fake_build)
    def test_updates(self, build, info, check):
        info.return_value.stdout = "game PCSE00429 1.00"
        info.return_value.returncode = 0
        driver.prepare(self.args, self.data)
        dest = self.data / "game"
        for name in ("fs/savedata0/save", "settings.ini", "textures/import/PCSE00429/test"):
            (dest / name).write_bytes(b"keep")
        (self.args.game / "translation").touch()
        driver.prepare(self.args, self.data)
        self.args.game = None
        with redirect_stdout(StringIO()) as log:
            driver.prepare(self.args, self.data)
        self.assertIn("progress 1 Already built", log.getvalue())
        self.assertEqual(build.call_count, 2)
        (dest / "game60.img").unlink()
        build.side_effect = RuntimeError("cancelled")
        with self.assertRaises(RuntimeError):
            driver.prepare(self.args, self.data)
        self.assertFalse((dest / ".ready").exists())
        (self.data / "cache/build").mkdir()
        (self.data / "cache/build/interrupted").touch()
        build.side_effect = fake_build
        driver.prepare(self.args, self.data)
        self.assertTrue((dest / "source/translation").exists())
        self.assertTrue((dest / ".ready").is_file())
        for name in ("fs/savedata0/save", "settings.ini", "textures/import/PCSE00429/test"):
            self.assertEqual((dest / name).read_bytes(), b"keep")

    def test_missing_copy(self):
        self.args.game = None
        with self.assertRaisesRegex(SystemExit, "wrong-input game"):
            driver.prepare(self.args, self.data)


if __name__ == "__main__":
    unittest.main()
