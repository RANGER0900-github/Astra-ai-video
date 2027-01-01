# Astra-ai-video
## [Enchanted Edition · 1080p and Gemini workshop](enchanted/START.md)

[Download the film and complete training ZIP](https://github.com/RANGER0900-github/Astra-ai-video/releases/tag/enchanted-v1) · [40-shot visual guide](enchanted/guide/ATLAS.md) · [Gemini prompt](enchanted/PROMPT.txt)

![Enchanted Edition](enchanted/guide/cover.jpg)

The revised edition includes the crown handoff, new courtyard, voice and effects. The files below document the earlier 720p cuts.

## Original editions

**The Bell of North Tower** follows a guard who recognizes a gift around the neck of the dragon he has been ordered to shoot. This repository contains the film, its procedural 3D engine, the performances, and the production record.

![Five frames from the completed film](docs/cover.jpg)

**[Read the production guide](PRODUCTION.md)** · [40-shot storyboard](docs/atlas.jpg) · [Camera and edit decisions](docs/shots.md) · [Narration takes](docs/voice.csv) · [Every output frame](docs/conform.csv)

| Film | Watch or download | Contents |
|---|---|---|
| Final | [67 s · 30 fps · Charon](https://raw.githubusercontent.com/RANGER0900-github/Astra-ai-video/main/films/North-Tower-Charon.mp4) | Two narration takes, revised captions and timing, supplied music |
| First original cut | [81 s · 24 fps](https://raw.githubusercontent.com/RANGER0900-github/Astra-ai-video/main/films/North-Tower.mp4) | Original orchestral score and first narrator |

Both films are vertical 720 × 1280. The final movie includes a third-party recording supplied for this edit. This project grants no music rights. Check clearance before reposting. The source track and private reference video are excluded.

## Start here

From the repository root on Linux with Python 3.12, FFmpeg with libx264, Mesa EGL and OpenGL 3.3 available, run the following. For Debian install packages including ffmpeg, libegl1, libgl1-mesa-dri, libgl1 and python3-venv. Use a 3.12 interpreter for the pinned dependencies.

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
sha256sum -c films/SHA256SUMS
bash build.sh smoke
bash build.sh final
```

The smoke test checks the delivered media format and renders a midpoint in all 40 shots. The final build renders fresh images and copies the audio stream from the finished movie. Neither needs a key. Output goes to `build/North-Tower-Charon.mp4`. The build resumes from `raw/`. Move that directory aside after changing the world or camera code. Keep at least 2 GB free. Avoid concurrent builds in the same checkout.

- `bash build.sh original` builds the 81-second version with separate audio stems.
- `bash build.sh remix "/path/to/Golden-brown-slow.mp3"` remixes from stems using your own authorized copy of the exact upload. This overwrites local scratch WAVs including `song.wav`. Keep input files outside the checkout.
- `python tools/verify.py` checks the final movie and decodes both streams.
- `python tools/atlas.py` refreshes the shot images, timeline and CSV files from the included final film. The filenames are fixed in the script.
- `python tools/analyze.py input.mp4 analysis.csv` measures a new reference without exporting pictures.

See [the production guide](PRODUCTION.md) for the story, rig, camera, lighting, audio, limitations, test results and instructions for another AI. Fredoka is bundled with its [font license](OFL.txt). No credentials are required for normal use.
