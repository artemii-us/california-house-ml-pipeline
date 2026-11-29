import argparse
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST_PATH = ROOT / "hash_manifest.json"
DATA_PATH = ROOT / "data/raw/california_housing.csv"


def calculate_sha256(path: Path) -> str:
    """Calculate SHA-256 hash of a file."""
    sha256 = hashlib.sha256()

    with path.open("rb") as file:
        for chunk in iter(lambda: file.read(1024 * 1024), b""):
            sha256.update(chunk)

    return sha256.hexdigest()


def generate_manifest() -> None:
    """Generate a manifest for the raw dataset."""
    if not DATA_PATH.is_file():
        raise FileNotFoundError(f"Dataset not found: {DATA_PATH}")

    manifest = {
        "files": [
            {
                "path": DATA_PATH.relative_to(ROOT).as_posix(),
                "sha256": calculate_sha256(DATA_PATH),
                "size_bytes": DATA_PATH.stat().st_size,
            }
        ]
    }

    MANIFEST_PATH.write_text(
        json.dumps(manifest, indent=2),
        encoding="utf-8",
    )

    print(f"Manifest created: {MANIFEST_PATH}")
    print(json.dumps(manifest, indent=2))


def verify_manifest() -> bool:
    """Verify dataset integrity using the saved manifest."""
    if not MANIFEST_PATH.is_file():
        raise FileNotFoundError("Hash manifest not found.")

    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    all_valid = True

    for item in manifest["files"]:
        path = ROOT / item["path"]

        if not path.is_file():
            print(f"MISSING: {item['path']}")
            all_valid = False
            continue

        actual_hash = calculate_sha256(path)
        actual_size = path.stat().st_size

        hash_ok = actual_hash == item["sha256"]
        size_ok = actual_size == item["size_bytes"]

        if hash_ok and size_ok:
            print(f"OK: {item['path']}")
        else:
            print(f"MISMATCH: {item['path']}")
            print(f"Expected SHA-256: {item['sha256']}")
            print(f"Actual SHA-256:   {actual_hash}")
            print(f"Expected size: {item['size_bytes']}")
            print(f"Actual size:   {actual_size}")
            all_valid = False

    return all_valid


def main() -> int:
    parser = argparse.ArgumentParser(description="Dataset integrity management.")
    parser.add_argument(
        "command",
        choices=["generate", "verify"],
        help="Generate or verify dataset manifest.",
    )

    args = parser.parse_args()

    try:
        if args.command == "generate":
            generate_manifest()
            return 0

        if args.command == "verify":
            return 0 if verify_manifest() else 1

    except (OSError, ValueError, KeyError, json.JSONDecodeError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1

    return 1


if __name__ == "__main__":
    sys.exit(main())
