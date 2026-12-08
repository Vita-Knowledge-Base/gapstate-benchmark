"""Materialize answer-free GapState evidence from authorized upstream media."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
from typing import Any
import urllib.request


def _read_jsonl(path: Path) -> list[dict[str, Any]]:
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(2**20), b""):
            digest.update(block)
    return digest.hexdigest()


def _download(url: str, target: Path) -> None:
    request = urllib.request.Request(url, headers={"User-Agent": "gapstate-benchmark/1.0"})
    with urllib.request.urlopen(request, timeout=180) as response, target.open("wb") as out:
        shutil.copyfileobj(response, out)


def materialize_episode(
    episode: dict[str, Any],
    source_dir: Path,
    evidence_dir: Path,
    *,
    download: bool = False,
) -> dict[str, Any]:
    source = episode["source"]
    source_path = source_dir / f"{episode['episode_id']}.mp4"
    if not source_path.exists():
        if source["gated_access"]:
            raise FileNotFoundError(
                f"{source_path} is missing. Obtain authorized upstream access and place "
                "the exact source at this path; gated media is never downloaded automatically."
            )
        if not download:
            raise FileNotFoundError(
                f"{source_path} is missing. Re-run with --download-public-sources or place "
                "the exact upstream source at this path."
            )
        source_path.parent.mkdir(parents=True, exist_ok=True)
        _download(source["url"], source_path)
    got = _sha256(source_path)
    if got != source["sha256"]:
        raise ValueError(
            f"source hash mismatch for {episode['episode_id']}: {got} != {source['sha256']}"
        )
    if source_path.stat().st_size != source["bytes"]:
        raise ValueError(f"source byte-size mismatch for {episode['episode_id']}")

    outputs = []
    target_dir = evidence_dir / episode["episode_id"]
    target_dir.mkdir(parents=True, exist_ok=True)
    for item in episode["evidence"]:
        target = target_dir / f"{item['stage']}.jpg"
        spec = item["extraction"]
        command = [
            "ffmpeg",
            "-hide_banner",
            "-loglevel",
            "error",
            "-threads",
            "1",
            "-ss",
            str(item["seconds"]),
            "-i",
            str(source_path),
            "-frames:v",
            str(spec["frames"]),
            "-vf",
            (
                f"scale={spec['scale_width']}:{spec['scale_height']}:"
                f"out_range=full,format={spec['pixel_format']}"
            ),
            "-q:v",
            str(spec["jpeg_quality"]),
            "-y",
            str(target),
        ]
        subprocess.run(command, check=True)
        frame_hash = _sha256(target)
        if frame_hash != item["frame_sha256"]:
            raise ValueError(
                f"evidence hash mismatch for {item['evidence_id']}: "
                f"{frame_hash} != {item['frame_sha256']}. "
                "Use the pinned upstream source and a compatible FFmpeg build."
            )
        outputs.append(
            {
                "evidence_id": item["evidence_id"],
                "stage": item["stage"],
                "path": str(target),
                "sha256": frame_hash,
            }
        )
    return {"episode_id": episode["episode_id"], "outputs": outputs}


def cli() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--episodes",
        type=Path,
        default=Path("tasks/v1.0/episodes.jsonl"),
    )
    parser.add_argument("--source-dir", type=Path, required=True)
    parser.add_argument("--evidence-dir", type=Path, required=True)
    parser.add_argument("--episode-id")
    parser.add_argument("--download-public-sources", action="store_true")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()

    episodes = _read_jsonl(args.episodes)
    if args.episode_id:
        episodes = [row for row in episodes if row["episode_id"] == args.episode_id]
        if len(episodes) != 1:
            raise ValueError(f"unknown or duplicate episode ID: {args.episode_id}")
    results = [
        materialize_episode(
            episode,
            args.source_dir,
            args.evidence_dir,
            download=args.download_public_sources,
        )
        for episode in episodes
    ]
    payload = {
        "schema": "vita-materialization-report-v1",
        "episodes": len(results),
        "evidence_files": sum(len(row["outputs"]) for row in results),
        "results": results,
    }
    text = json.dumps(payload, indent=2, sort_keys=True) + "\n"
    if args.output:
        args.output.write_text(text)
    else:
        print(text, end="")


if __name__ == "__main__":
    cli()
