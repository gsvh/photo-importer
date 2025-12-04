#!/usr/bin/env python3
import hashlib
import shutil
from datetime import datetime
from pathlib import Path

# ---------------------------------------------------------
# CONFIG
# ---------------------------------------------------------

# All the possible card mount points you might use
CARD_ROOTS = [
    Path("/Volumes/Untitled/DCIM/100MSDCF"),
    # Add more if you ever use different cards/mount points
]

# Where to put your photos (year/month/day structure will be built under this)
DEST_ROOT = Path.home() / "Pictures"

# Which file types to import (add/remove as you like)
PHOTO_EXTENSIONS = {
    ".jpg", ".jpeg", ".png", ".heic",
    ".cr2", ".cr3", ".nef", ".arw", ".rw2", ".orf", ".raf",
    ".dng",
}
VIDEO_EXTENSIONS = {
    ".mp4", ".mov", ".m4v", ".avi", ".mkv",
}
ALL_EXTENSIONS = PHOTO_EXTENSIONS | VIDEO_EXTENSIONS

# Month and weekday names (all lower case)
MONTHS = {
    1: "januarie",
    2: "februarie",
    3: "maart",
    4: "april",
    5: "mei",
    6: "junie",
    7: "julie",
    8: "augustus",
    9: "september",
    10: "oktober",
    11: "november",
    12: "desember",
}

WEEKDAYS = {
    0: "maandag",   
    1: "dinsdag",   
    2: "woensdag",  
    3: "donderdag", 
    4: "vrydag",    
    5: "saterdag",  
    6: "sondag",    
}


# ---------------------------------------------------------
# CORE FUNCTIONS
# ---------------------------------------------------------

def compute_sha256(path: Path, chunk_size: int = 1024 * 1024) -> str:
    """Compute SHA256 hash of a file."""
    h = hashlib.sha256()
    with path.open("rb") as f:
        while True:
            chunk = f.read(chunk_size)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()


def get_file_date(path: Path) -> datetime:
    """
    Get the date for organizing the file.
    Currently uses the file's modification time on the card.
    (We can later switch to EXIF date if you want.)
    """
    ts = path.stat().st_mtime
    return datetime.fromtimestamp(ts)


def build_destination_path(dest_root: Path, file_date: datetime) -> Path:
    """
    Build destination path as:
      <dest_root>/<YEAR>/<MM-month>/<DD-weekday>/
    Example:
      ~/Pictures/2025/01-januarie/07-dinsdag
    """
    year_str = file_date.strftime("%Y")

    month_num = file_date.month
    month_name = MONTHS[month_num]
    month_dir = f"{month_num:02d}-{month_name}"

    day_num = file_date.day
    weekday_name = WEEKDAYS[file_date.weekday()]
    day_dir = f"{day_num:02d}-{weekday_name}"

    return dest_root / year_str / month_dir / day_dir


def find_files(card_root: Path):
    """Yield all candidate files under card_root with supported extensions."""
    for path in card_root.rglob("*"):
        if path.is_file() and path.suffix.lower() in ALL_EXTENSIONS:
            yield path


def copy_with_verification(src: Path, dst: Path) -> bool:
    """
    Copy src to dst (creating parent dirs), then verify by comparing size and SHA256.
    Returns True if verification passes, False otherwise.
    """
    dst.parent.mkdir(parents=True, exist_ok=True)

    if dst.exists():
        # If a file already exists with same size and hash, treat as already copied.
        existing_size = dst.stat().st_size
        src_size = src.stat().st_size
        if existing_size == src_size:
            # Double-check with hashes for safety
            if compute_sha256(dst) == compute_sha256(src):
                print(f"SKIP (already exists & matches): {dst}")
                return True
        # If conflict, rename destination by adding a suffix
        base = dst.stem
        ext = dst.suffix
        counter = 1
        while True:
            new_name = f"{base}_{counter}{ext}"
            new_dst = dst.with_name(new_name)
            if not new_dst.exists():
                dst = new_dst
                break
            counter += 1

    print(f"COPY  {src} -> {dst}")
    shutil.copy2(src, dst)

    # Verification: size + hash
    if dst.stat().st_size != src.stat().st_size:
        print(f"!! SIZE MISMATCH: {src} vs {dst}")
        return False

    src_hash = compute_sha256(src)
    dst_hash = compute_sha256(dst)

    if src_hash != dst_hash:
        print(f"!! HASH MISMATCH: {src} vs {dst}")
        return False

    return True


def delete_originals(files):
    """Delete original files from card (with basic error handling)."""
    for path in files:
        try:
            print(f"DELETE {path}")
            path.unlink()
        except Exception as e:
            print(f"Failed to delete {path}: {e}")


def process_card(card_root: Path, dest_root: Path):
    """Handle one card: scan, copy, verify, optionally delete."""
    print("=" * 60)
    print(f"Processing card at: {card_root}")
    print(f"Destination root:  {dest_root}")
    print("Scanning for files...")

    files = list(find_files(card_root))
    if not files:
        print("No supported photo/video files found on this card.")
        return

    print(f"Found {len(files)} files to import.")

    all_ok = True

    for src in files:
        date = get_file_date(src)
        dest_dir = build_destination_path(dest_root, date)
        dst = dest_dir / src.name

        ok = copy_with_verification(src, dst)
        if not ok:
            all_ok = False
            print("Stopping due to verification failure.")
            break
    if not all_ok:
        print("\nSome files failed verification. Originals were NOT deleted.")
        return

    print("\nAll files copied and verified successfully.")
    answer = input("Delete originals from this memory card? [y/N]: ").strip().lower()
    if answer in ("y", "yes"):
        delete_originals(files)
        print("Originals deleted from card.")
    else:
        print("Originals left on card.")


# ---------------------------------------------------------
# MAIN
# ---------------------------------------------------------

def main():
    existing_cards = [
        p for p in CARD_ROOTS
        if p.exists() and p.is_dir()
    ]

    if not existing_cards:
        print("No known card paths found.")
        print("Check that your card is mounted and that CARD_ROOTS is correct in this script.")
        return

    print("Detected the following card(s):")
    for p in existing_cards:
        print(f"  - {p}")

    for card_root in existing_cards:
        process_card(card_root, DEST_ROOT)


if __name__ == "__main__":
    main()
