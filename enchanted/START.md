# Start here · The Bell of North Tower

After extraction, open **WATCH.html** in a browser next to study.mp4 and guide/. Choose a setup or click Shared grip. The HTML viewer needs no server.

![Five moments](guide/cover.jpg)

This is a working 3D short, a small film school and an exercise for the next director. [Play the study copy](study.mp4) first. Its 432 × 768 picture keeps the ZIP light. Its Charon and effects track is the reference for the public build. [Get the full 1080p film and ZIP](https://github.com/RANGER0900-github/Astra-ai-video/releases/tag/enchanted-v1). Both public movies omit the third-party song. The private mix can be used locally with permission.

## First 15 minutes

1. Open [GEMINI.md](GEMINI.md) and [the workshop](guide/CLASS.md). Watch without sound and write down who gives the crown to whom. Listen without video and mark the moment you expect the handoff. Compare [setup 02](guide/shot02.jpg) and [the lens tests](guide/lenses.jpg).
2. Work in this directory. In a clone, first run `cd enchanted`. In the ZIP open the folder containing this file. Use Python 3.12 on Linux with FFmpeg, libx264 and Mesa EGL. On Debian or Ubuntu install ffmpeg, libegl1, libgl1-mesa-dri, libgl1 and the venv package for your Python version. No model or cloud GPU is required.

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
export LP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1
python -c 'from world import ctx; print(ctx.info["GL_RENDERER"])'
python lab.py first.jpg --compare
python render_clip.py 2.67 5.32 crown.mp4
bash proof.sh A
```

3. Open first.jpg and crown.mp4. Compare each sheet in proofs/A with [the atlas](guide/ATLAS.md). Copy review.csv to your working folder and log the evidence. The next revision should use B. The clip is silent to expose weak acting. For a case study in editing code, do the exercise at the end of CLASS.md.
4. Build the full film only after the contact tests. Use a fresh output name. run.sh overwrites the destination and resumes completed chunks from parts. Never use an input as the destination.

```bash
bash run.sh study.mp4 out.mp4
python verify.py --file out.mp4 --render
python verify.py --file out.mp4
bash check.sh out.mp4 study.mp4
```

The first verification tests geometry at 40 camera midpoints. The second decodes the entire output. The two audio hashes printed by check.sh should match. To restore the authorized private audio use `bash run.sh /absolute/path/to/North-Tower-Enchanted.mp4 private.mp4` with your local finished 67-second film. An arbitrary song alone would replace all voices.

## Where to look

- [Workshop](guide/CLASS.md) includes the camera, acting, shader, voice, API, mix and repair workflow. [Shot atlas](guide/ATLAS.md) has 120 film samples. [Timing](guide/timeline.csv) identifies each output frame. [Measurements](guide/frames.csv) describe changes in the decoded video. [Voice edit](guide/voice.csv) lists the source selections.
- [Renderer](world.py) and [director](film.py) contain the models and stage directions. [Audio](master.py), [captions](captions.py), [post](post.py), [encoder](cut.py) and [verification](verify.py) run locally. [Asset credits](README.md) cover Poly Haven and Fredoka.
- [Earlier production notebook](https://github.com/RANGER0900-github/Astra-ai-video/blob/main/PRODUCTION.md) documents the original 720p edition. Use this folder for the revised picture. [Prompt](PROMPT.txt) is ready to paste.
