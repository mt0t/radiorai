# radiorai 📻

A simple Python CLI tool to check what's on air on Radio Rai (Italian public radio) and stream it directly from your terminal.

## Usage

### Check Now Playing
Run it interactively to see all channels and choose one:
```bash
radiorai now
```

Or specify a channel directly using its number or name:
```bash
radiorai now -c 3
# or
radiorai now -c "Rai Radio 3"
```

![Now playing example with Battiti](docs/screenshots/now_battiti.png)
*Example of the interactive selection and `now` output.*

### List Channels
Show all available channels and what is currently playing:
```bash
radiorai channels
```

### Play Stream
Start streaming a channel (requires `mpv`):
```bash
radiorai play -c 3
```

---

## Disclaimer

**Personal Use Only**: This tool was developed purely for personal use and to suit my specific listening habits (mostly Rai Radio 3, [see this](#program-specifics--limitations)).

**No Guarantees**: There are no guarantees regarding the quality, stability, or working state of this software. APIs used by this tool are unofficial and may change at any time without notice, which could break functionality. Use it at your own risk.

**AI Assisted**: This project was developed with the assistance of AI (Gemini).

---

## Features

- **List Channels**: See all available Radio Rai channels and their current programs.
- **Now Playing**: Get detailed information about the current program, including descriptions and tracklists.
- **Stream Audio**: Play live radio streams directly using `mpv`.

## Prerequisites

- **Python 3.14+**
- **mpv**: Required for audio playback (`radiorai play`).

## Installation

### For Users (Global)
The recommended way to install the tool globally so you can use it anywhere is via [pipx](https://github.com/pypa/pipx):

```bash
git clone https://github.com/yourusername/radiorai.git
cd radiorai
pipx install .
```
After this, you can simply run `radiorai` from any terminal.

### For Developers
If you want to contribute or run it in a virtual environment:

1. Install [Poetry](https://python-poetry.org/).
2. Install dependencies:
   ```bash
   poetry install
   ```
3. Run via poetry:
   ```bash
   poetry run radiorai --help
   ```

## Program Specifics & Limitations

The `now` command and the metadata parsing logic are specifically optimized for a few programs:
- **Battiti**: Enhanced tracklist parsing (extracts "Song - Artist" from the description).
- **Ad alta voce**: Improved display of book titles and episode information.

Because Radio Rai's API provides data in inconsistent formats across different shows, the information displayed for other programs might be less detailed or formatted poorly.

## License

This project is open-source and available under the MIT License.
