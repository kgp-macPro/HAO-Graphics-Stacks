#!/usr/bin/env python3
"""Release-check regressions on private copies of actual published metadata."""
import copy
import hashlib
import json
from pathlib import Path
import shutil
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import verify_repo


class ReleaseChecks(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        source = verify_repo.ROOT
        self.package = self.root / "tools/rdna3"
        shutil.copytree(source / "tools/rdna3", self.package)
        shutil.copy2(source / "upstreams.json", self.root / "upstreams.json")
        self.context = patch.object(verify_repo, "ROOT", self.root)
        self.context.start()
        self.addCleanup(self.context.stop)
        self.manifest_path = self.package / "source-manifest.json"
        self.manifest = json.loads(self.manifest_path.read_text())

    def save_manifest(self):
        self.manifest_path.write_text(json.dumps(self.manifest))

    def test_published_metadata_passes(self):
        verify_repo.check_upstreams()
        verify_repo.check_rdna3_sources()

    def test_each_new_upstream_requires_license(self):
        path = self.root / "upstreams.json"
        original = json.loads(path.read_text())
        for name in ("rednavi-selected-gc11", "vermilion-selected-queue"):
            with self.subTest(upstream=name):
                data = copy.deepcopy(original)
                del data["sources"][name]["license"]
                path.write_text(json.dumps(data))
                with self.assertRaisesRegex(ValueError, "licence and role required"):
                    verify_repo.check_upstreams()

    def test_modified_tracked_source_fails(self):
        with (self.package / "README.md").open("a") as stream:
            stream.write("\nUnrecorded change\n")
        with self.assertRaisesRegex(ValueError, "checksum differs"):
            verify_repo.check_rdna3_sources()

    def test_unlisted_file_fails(self):
        (self.package / "unexpected.txt").write_text("unlisted")
        with self.assertRaisesRegex(ValueError, "inventory does not list every file"):
            verify_repo.check_rdna3_sources()

    def test_binary_is_rejected_even_with_matching_hash(self):
        relative = "unexpected.metallib"
        data = b"test shader archive"
        (self.package / relative).write_bytes(data)
        self.manifest["files"][relative] = hashlib.sha256(data).hexdigest()
        self.save_manifest()
        with self.assertRaisesRegex(ValueError, "generated binary"):
            verify_repo.check_rdna3_sources()

    def test_hardware_claim_does_not_pass_source_boundary(self):
        self.manifest["hardware_tests"] = "PASSED"
        self.save_manifest()
        with self.assertRaisesRegex(ValueError, "hardware-open boundary"):
            verify_repo.check_rdna3_sources()


if __name__ == "__main__":
    unittest.main()
