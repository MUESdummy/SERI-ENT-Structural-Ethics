"""Constructed regression controls. Uses no archived payloads."""
import hashlib
import json
import unittest
from check_sealed_archive import check_inventory, check_public, verify


class ArchiveChecks(unittest.TestCase):
    def setUp(self):
        self.data = {"a.bin": b"one", "b.bin": b"two", "standalone.bin": b"three"}
        parts = [dict(path=p, bytes=len(v), sha256=hashlib.sha256(v).hexdigest())
                 for p, v in list(self.data.items())[:2]]
        self.doc = dict(format=1, bytes=6, parts=parts, sha256=hashlib.sha256(b"onetwo").hexdigest())

    def run_check(self):
        self.data["volumes.json"] = json.dumps(self.doc).encode()
        return verify(self.data, self.data.__getitem__)

    def test_public_boundary(self):
        old = {"record": "a" * 40}
        check_public({"src/example.py": "b" * 40}, old)
        with self.assertRaisesRegex(ValueError, "protected object"):
            check_public({"renamed.txt": "a" * 40}, old)
        for name in ("archives/TBoS/part", "TBoS_001.zip", "nested/TＢoS/part",
                     "new.BIN", "a.PEM.bak", ".env.local", "x/p.key", "SERI-Continuity/file"):
            with self.subTest(name=name), self.assertRaisesRegex(ValueError, "restricted"):
                check_public({name: "b" * 40}, old)

    def test_counts(self):
        self.assertEqual(self.run_check(), dict(manifests=1, groups=1, parts=2, standalone=1))

    def test_one_byte(self):
        self.data["a.bin"] = b"One"
        self.assertRaisesRegex(ValueError, "part digest", self.run_check)

    def test_missing(self):
        del self.data["b.bin"]
        self.assertRaisesRegex(ValueError, "missing", self.run_check)

    def test_reordered(self):
        self.doc["parts"].reverse()
        self.assertRaisesRegex(ValueError, "volume digest", self.run_check)

    def test_repeated(self):
        self.doc["parts"][1] = self.doc["parts"][0]
        self.assertRaisesRegex(ValueError, "duplicate", self.run_check)

    def test_truncated(self):
        self.data["a.bin"] = b"on"
        self.assertRaisesRegex(ValueError, "part length", self.run_check)

    def test_protected_file(self):
        self.assertRaisesRegex(ValueError, "changed", check_inventory, {"p": "a"}, {"p": "b"})
        self.assertRaisesRegex(ValueError, "missing", check_inventory, {"p": "a"}, {})

    def test_duplicate_key(self):
        self.data["volumes.json"] = b'{"format":1,"format":1}'
        self.assertRaisesRegex(ValueError, "duplicate key", verify, self.data, self.data.__getitem__)


if __name__ == "__main__":
    unittest.main()
