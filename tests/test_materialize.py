import hashlib
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from vita_benchmark.materialize import materialize_episode


class MaterializeTest(unittest.TestCase):
    def test_gated_source_is_never_downloaded_automatically(self):
        episode = {
            "episode_id": "ep-gated",
            "source": {
                "gated_access": True,
                "url": "https://example.invalid/restricted.mp4",
                "sha256": "0" * 64,
                "bytes": 1,
            },
            "evidence": [],
        }
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            with self.assertRaisesRegex(FileNotFoundError, "authorized upstream access"):
                materialize_episode(
                    episode,
                    root / "sources",
                    root / "evidence",
                    download=True,
                )

    def test_source_hash_fails_closed_before_ffmpeg(self):
        data = b"not-the-pinned-video"
        episode = {
            "episode_id": "ep-hash",
            "source": {
                "gated_access": False,
                "url": "https://example.invalid/public.mp4",
                "sha256": "f" * 64,
                "bytes": len(data),
            },
            "evidence": [],
        }
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            source_dir = root / "sources"
            source_dir.mkdir()
            (source_dir / "ep-hash.mp4").write_bytes(data)
            with self.assertRaisesRegex(ValueError, "source hash mismatch"):
                materialize_episode(episode, source_dir, root / "evidence")


if __name__ == "__main__":
    unittest.main()
