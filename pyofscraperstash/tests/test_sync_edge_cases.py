"""Run from the pyofscraperstash folder: python -m unittest discover -s tests"""

import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
# The module opens a debug log in the current folder when it is imported.
_workdir = tempfile.TemporaryDirectory()
os.chdir(_workdir.name)

from pyofscraperstash import __main__ as sync  # noqa: E402


class NoUsablePathTest(unittest.TestCase):
    """A batch in which no row yields a path must be skipped, not crash the sync."""

    def setUp(self):
        self.stash = mock.Mock()
        for patcher in (
            mock.patch.object(sync, "StashInterface", return_value=self.stash),
            mock.patch.dict(sync.runtime_settings, {"stashapp": {}}),
        ):
            patcher.start()
            self.addCleanup(patcher.stop)

    def test_no_conditions(self):
        self.assertEqual(sync.create_nested_path_or_conditions([]), {})

    def test_scene_rows_without_a_path(self):
        rows = [{"media_id": 1, "filename": None}]
        with mock.patch.object(
            sync, "parse_media_row_to_studio_code", side_effect=ValueError("no name")
        ):
            result = sync.process_db_row_scene_files(rows, "someone", sleep=False)
        self.assertEqual(result, [])
        self.assertEqual(self.stash.mock_calls, [])

    def test_image_rows_with_an_empty_path(self):
        with mock.patch.object(sync.os.path, "splitext", return_value=("", "")):
            result = sync.process_db_row_image_files(
                [{"filename": "x"}], "someone", sleep=False
            )
        self.assertEqual(result, [])
        self.assertEqual(self.stash.mock_calls, [])


if __name__ == "__main__":
    unittest.main()
