# The Bell of North Tower — Enchanted Edition
**[Start the Gemini workshop](START.md)** · [Visual atlas](guide/ATLAS.md) · [Director’s guide](guide/CLASS.md)


67-second vertical fantasy film. Every output frame is rendered from a 3D scene. The default build copies the Charon and effects track from study.mp4. The third-party music is excluded. The optional acting.py client uses a private environment variable for new performances. The bundled film renders offline.

## Build

Run inside this directory on Linux with Python 3.12, FFmpeg including libx264, libegl1 and libgl1-mesa-dri.

    python -m pip install -r requirements.txt
    bash run.sh study.mp4 output.mp4
    bash check.sh output.mp4 study.mp4

The render is divided into chunks of 150 frames plus a short tail. Completed MP4 chunks are reused. Move the parts directory aside before a full rebuild after editing. To preview the first two shots without text, run the following command and open test.jpg.

    python test.py .9 1.7 2.5 3.04 3.67 4.31 4.8 5.45

## Shot timing

The animation clock is 81 seconds. timing.py maps it to the spoken 67-second performance. test.py uses the animation clock and accepts groups of eight times. cut.py samples that clock directly at each 30 fps delivery frame. It draws captions in playback time. No 24 fps frame duplication or old movie pixels are used.

- film.py controls character poses, camera, prop trajectories and contact points. In the opening offer, both pairs of wrists follow one crown transform. As the guard closes his hands, the king releases and the crown follows the guard. The close shot of the little bell uses a second shared transfer.
- world.py builds the characters, cloth strips, hands, jewellery, trees, flower beds, castle towers and mountains. ModernGL renders instanced geometry in a depth pass and a colour pass. The character proportions are deliberately toy-like.
- material.glsl combines a moving photographic sky, stone and moss texture sampling, metal reflections, procedural cloth weave, directional shadows and distance haze. post.py applies bloom, edge shading, particles and caption overlays.
- Check the moment the arrow reaches the silhouette, the crown bouncing on the paving and the last chest plate fracture before the wings extend. check.sh decodes the whole cut, prints stream metadata and computes two audio stream hashes which should agree.

## Asset credits

Poly Haven CC0 assets used for the sky and materials

- https://polyhaven.com/a/kloofendal_48d_partly_cloudy_puresky (tone-mapped to sky0.jpg)
- https://polyhaven.com/a/cobblestone_floor_08
- https://polyhaven.com/a/mossy_rock

Fredoka font under the SIL Open Font License, included as OFL.txt. The accompanying soundtrack retains its original rights.
