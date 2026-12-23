"""Tests of the links' check (`scripts/check-links.py`).

Run by `scripts/check.sh`; on its own: `python3 scripts/test-check-links.py`.
Only the Python standard library is used.
"""

import importlib.util
import sys
import tempfile
import unittest
from pathlib import Path

# The script's name has a dash, so it is loaded from its path.
SCRIPT = Path(__file__).resolve().parent / "check-links.py"
specification = importlib.util.spec_from_file_location("check_links", SCRIPT)
check_links = importlib.util.module_from_spec(specification)
specification.loader.exec_module(check_links)

# Every folder Python lists, however the script walks the files.
opened_folders = []


def remember_opened_folder(event, arguments):
    if event == "os.scandir":
        opened_folders.append(Path(str(arguments[0])))


sys.addaudithook(remember_opened_folder)


class SiblingRepositoryTests(unittest.TestCase):
    def setUp(self):
        temporary_folder = tempfile.TemporaryDirectory()
        self.addCleanup(temporary_folder.cleanup)
        self.repository = Path(temporary_folder.name) / "atelier-core"
        for folder in ("src", "target/debug/deps", ".git/objects"):
            (self.repository / folder).mkdir(parents=True)
        opened_folders.clear()

    def write(self, path, text):
        (self.repository / path).write_text(text)

    def test_the_build_folder_is_never_opened(self):
        # A build running at the same time removes folders from `target/`:
        # opening one that has just gone would stop the check.
        check_links.check_repository(self.repository)
        opened = {
            folder.relative_to(self.repository).parts[:1]
            for folder in opened_folders
            if self.repository in folder.parents
        }
        self.assertEqual(opened, {("src",)})

    def test_broken_links_outside_the_build_folder_are_found(self):
        self.write("README.md", "[gone](missing.md)\n")
        self.write("src/README.md", "[gone](missing.md)\n")
        self.write("src/lib.rs", "// See ADR 9999 and guide/missing.md.\n")
        self.assertEqual(len(check_links.check_repository(self.repository)), 4)

    def test_files_of_the_build_folder_are_not_checked(self):
        self.write("target/README.md", "[gone](missing.md)\n")
        self.write("target/debug/generated.rs", "// ADR 9999\n")
        self.assertEqual(check_links.check_repository(self.repository), [])


if __name__ == "__main__":
    unittest.main()
