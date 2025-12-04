# Photo Import Script

## Output Format

Creates an organized folder structure in your destination directory:

```
~/Pictures/
├── 2025/
│   ├── 01-januarie/
│   │   ├── 07-dinsdag/
│   │   │   ├── IMG_1234.jpg
│   │   │   └── VID_5678.mp4
│   │   └── 08-woensdag/
│   └── 02-februarie/
└── 2024/
```

## Usage

1. Insert your camera memory card
2. Run the script:
   ```bash
   python3 import_photos.py
   ```
3. The script will:
   - Scan for supported files on detected cards
   - Copy files with SHA256 verification
   - Organize by date (year/month/day)
   - Optionally delete originals from card

## Customization

### Memory Card Path

Edit [`CARD_ROOTS`](import_photos.py:12) to point to your card's photo directory:

```python
CARD_ROOTS = [
    Path("/Volumes/YourCard/DCIM/100MSDCF"),
    # Add multiple mount points if needed
]
```

### Destination Directory

Change [`DEST_ROOT`](import_photos.py:18) to set where photos are stored:

```python
DEST_ROOT = Path.home() / "Pictures"  # Default: ~/Pictures
```

### Language/Naming

Modify [`MONTHS`](import_photos.py:32) and [`WEEKDAYS`](import_photos.py:47) dictionaries for different languages or naming preferences.

### File Types

Add or remove extensions in [`PHOTO_EXTENSIONS`](import_photos.py:21) and [`VIDEO_EXTENSIONS`](import_photos.py:26).

## Requirements

- Python 3.6+
- No external dependencies (uses standard library only)
- Memory card mounted and accessible
