### 1. AutoSubSync (Automatic Subtitle Synchronizer)

This tool utilizes the `ffsubsync` library to scan `.mkv` files in a specified directory (and its subdirectories). It locates the corresponding `.srt` or `.sub` file with the same name, analyzes the video's audio stream, and synchronizes the subtitle with millisecond precision.

**Features:**
* Recursive directory scanning.
* Compatible with Windows and Linux/Docker (Issues with spaces in filenames and system PATHs are resolved).
* Provides a Success/Error report upon completion.

**Requirements:**
* Python 3.x
* FFmpeg (Must be installed on the system and added to PATH)
* `pip install ffsubsync`

**Usage:**
Run the following commands inside the script's directory:

```bash
# To scan a specific directory:
python autosubsync.py "D:\Series\Season 01"

# To scan the current directory:
python autosubsync.py

```

**Running with Docker:**
To run in an isolated environment without manual installation:

```bash
docker build -t autosubsync .
docker run --rm -v "/media/archive:/data" autosubsync

```