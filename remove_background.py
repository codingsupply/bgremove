#!/usr/bin/env python3

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from rembg import new_session, remove


SUPPORTED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp", ".bmp", ".tif", ".tiff"}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Remove backgrounds from a file or a whole directory of images."
    )
    parser.add_argument("path", help="Image file or directory to process.")
    parser.add_argument(
        "--output",
        default="output",
        help="Output directory for generated PNG files. Default: output",
    )
    parser.add_argument(
        "--model",
        default=None,
        help="Optional rembg model name, for example u2net or u2netp.",
    )
    parser.add_argument(
        "--overwrite",
        action="store_true",
        help="Overwrite existing PNG files instead of skipping them.",
    )
    return parser.parse_args()


def iter_images(target: Path) -> list[Path]:
    if target.is_file():
        if target.suffix.lower() not in SUPPORTED_EXTENSIONS:
            raise ValueError(f"Unsupported image format: {target.name}")
        return [target]

    if not target.is_dir():
        raise FileNotFoundError(f"Path does not exist: {target}")

    return sorted(
        file_path
        for file_path in target.rglob("*")
        if file_path.is_file() and file_path.suffix.lower() in SUPPORTED_EXTENSIONS
    )


def output_path_for(source: Path, source_root: Path, output_dir: Path) -> Path:
    if source_root.is_file():
        return output_dir / f"{source.stem}.png"

    relative_parent = source.relative_to(source_root).parent
    return output_dir / relative_parent / f"{source.stem}.png"


def remove_background(image_path: Path, destination: Path, session, overwrite: bool) -> str:
    destination.parent.mkdir(parents=True, exist_ok=True)

    if destination.exists() and not overwrite:
        return f"skip  {image_path.name} -> {destination}"

    result = remove(image_path.read_bytes(), session=session)
    destination.write_bytes(result)
    return f"done  {image_path.name} -> {destination}"


def main() -> int:
    args = parse_args()
    target = Path(args.path).expanduser().resolve()
    output_dir = Path(args.output).expanduser().resolve()

    try:
        image_paths = iter_images(target)
    except (FileNotFoundError, ValueError) as exc:
        print(exc, file=sys.stderr)
        return 1

    if not image_paths:
        print("No supported image files found.", file=sys.stderr)
        return 1

    session = new_session(args.model) if args.model else new_session()
    print(f"Found {len(image_paths)} image(s).")

    for image_path in image_paths:
        destination = output_path_for(image_path, target, output_dir)
        print(remove_background(image_path, destination, session, args.overwrite))

    print("Finished.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
