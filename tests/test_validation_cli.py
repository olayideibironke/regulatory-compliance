import json
import pathlib
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
RUN = ROOT / "runs" / "run-20261125T120000Z"


class ValidationCliTests(unittest.TestCase):
    def invoke(self, run_root):
        return subprocess.run(
            [sys.executable, "-m", "regulatory_compliance.cli", "validate",
             "--run-root", str(run_root), "--schema", "snapshot.schema.json",
             "--deliverables", "deliverables"], cwd=ROOT, text=True,
            capture_output=True)

    def copied_run(self):
        temp = pathlib.Path(tempfile.mkdtemp(dir=ROOT / "runs"))
        shutil.copytree(RUN, temp / "run")
        return temp, temp / "run"

    def test_legacy_run_flags_actual_invalid_predecessor_hashes(self):
        # The original November snapshots contain mismatched hashes.
        # Do not weaken the validator or pretend this historic run is valid.
        result = self.invoke(RUN)
        self.assertNotEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn('predecessor_hash', result.stdout)
        self.assertIn('001-scope.json', result.stdout)
        self.assertIn('007-publication-validation.json', result.stdout)

    def test_missing_stage_fails(self):
        temp, run = self.copied_run()
        try:
            (run / "snapshots" / "004-evidence-reconciliation.json").unlink()
            self.assertNotEqual(self.invoke(run).returncode, 0)
        finally:
            shutil.rmtree(temp)

    def test_missing_field_fails(self):
        temp, run = self.copied_run()
        try:
            path = run / "snapshots" / "001-scope.json"
            data = json.loads(path.read_text())
            del data["state"]["as_of"]
            path.write_text(json.dumps(data))
            self.assertNotEqual(self.invoke(run).returncode, 0)
        finally:
            shutil.rmtree(temp)

    def test_invalid_status_fails(self):
        temp, run = self.copied_run()
        try:
            path = run / "snapshots" / "003-authority-and-timing.json"
            data = json.loads(path.read_text())
            data["status"] = "bogus"
            path.write_text(json.dumps(data))
            self.assertNotEqual(self.invoke(run).returncode, 0)
        finally:
            shutil.rmtree(temp)

    def test_corrupt_predecessor_fails(self):
        temp, run = self.copied_run()
        try:
            path = run / "snapshots" / "003-authority-and-timing.json"
            data = json.loads(path.read_text())
            data["predecessor"]["sha256"] = "sha256:" + "0" * 64
            path.write_text(json.dumps(data))
            self.assertNotEqual(self.invoke(run).returncode, 0)
        finally:
            shutil.rmtree(temp)


if __name__ == "__main__":
    unittest.main()
