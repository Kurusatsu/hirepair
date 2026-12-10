import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
import doctor  # noqa: E402


def run(root, **kw):
    base = {"which": lambda n: "/bin/claude", "chrome": lambda: "/bin/chrome", "extension": lambda: True}
    base.update(kw)
    return {c["id"]: c for c in doctor.checks(root, **base)}


class Doctor(unittest.TestCase):
    def test_empty_folder_reports_cv_and_roles_missing(self):
        with tempfile.TemporaryDirectory() as d:
            r = run(d)
            self.assertEqual(r["cv"]["status"], "missing")
            self.assertEqual(r["roles"]["status"], "missing")
            self.assertEqual(r["chrome"]["status"], "ok")

    def test_ready_folder(self):
        with tempfile.TemporaryDirectory() as d:
            with open(os.path.join(d, "cv.local.md"), "w") as f:
                f.write("# CV\n")
            with open(os.path.join(d, "profile.local.yml"), "w") as f:
                f.write("approved_roles:\n  approved: true\n")
            self.assertEqual([c for c in run(d).values() if c["status"] == "missing"], [])

    def test_missing_tools_and_unknown_extension(self):
        with tempfile.TemporaryDirectory() as d:
            r = run(d, which=lambda n: None, chrome=lambda: None, extension=lambda: False, version=(3, 7, 0))
            for key in ("python", "claude", "chrome"):
                self.assertEqual(r[key]["status"], "missing")
                self.assertTrue(r[key]["fix"])
            self.assertEqual(r["extension"]["status"], "manual")

    def test_extension_lookup(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertFalse(doctor.extension_found([d]))
            os.makedirs(os.path.join(d, "Profile 2", "Extensions", doctor.EXTENSION_ID))
            self.assertTrue(doctor.extension_found([d]))


if __name__ == "__main__":
    unittest.main()
