# Directing a short in code

**Your first assignment** is to make a viewer understand a transfer of power with the sound off. The king has the crown. For an instant both characters carry its weight. Then the guard has it. The empty hands of the king are the evidence. This is why a beautiful close-up of a guard already wearing the crown was inadequate.

[Start](../START.md) · [Film](../study.mp4) · [40 setups](ATLAS.md) · [Voice decisions](voice.csv) · [Frame map](timeline.csv)

## 1 · Learn to see the cut

Watch once on a phone without pausing. Write the one detail that made you predict the ending. Watch again muted and cover the caption band. Write down what changed at each cut. Listen with the screen hidden and tap the stressed verbs. If the images suggest a different action, change the stage direction. A narrator can lie deliberately, as the guard does in the opening. Physical continuity still has to make sense.

In an editing copy run the following commands. Move the playhead by frame number in a player with stepping. For other material get the source rate first. For variable frame rate sources use decoded presentation timestamps.

```bash
ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate,duration,nb_frames study.mp4
python analyze.py study.mp4 my-scan.csv
ffmpeg -v error -i study.mp4 -vf 'select=between(n\,114\,140),scale=216:384,tile=9x3' -frames:v 1 grips.jpg
ffprobe -v error -select_streams v -show_entries frame=best_effort_timestamp_time -of csv=p=0 study.mp4 > times.csv
```

analyze.py scales each frame to 90 by 160 for inexpensive comparison. It measures mean absolute RGB change and weighted brightness on an 8-bit scale. A change above 23 that is a local maximum within four frames is a cut candidate. This film produced 44 candidate segments. There are 40 authored camera setups, including a setup with a separate foot insert. Flashes and fast moves can trigger false cuts. Compare with timeline.csv before editing. A low delta can be a necessary breath. A spike can be a flash, cut, occlusion or a single rogue frame. Inspect the frames on both sides. Metrics cannot tell you who is holding an object.

Study setup 11 beside 24. The bright bell, flared lip and ring recur at comparable sizes. If you remove the bell close-up from either side, the archer's decision becomes much harder to understand. In a new film, invent a clue the viewer can identify in silhouette and make recognizing it change the protagonist's action.

## 2 · Write from consequences backward

For a 60-second short try a first draft of roughly 100–125 spoken words. Record a scratch reading to find the real duration. Design a last image that changes the meaning of the first. Work backward to the decision, then the earlier clue. Cut any introduction the first two shots already explain. Give each character a physical objective and something they refuse to do.

| Screen time for a new one-minute film | Dramatic job | Visible evidence |
|---|---|---|
| 0–4 | Promise a mystery | An impossible result and one specific object |
| 4–14 | Earn trust | A small voluntary action with a cost |
| 14–25 | Plant the clue | The object changes hands in clear view |
| 25–36 | Force a choice | Establish threat, target and who gave the order |
| 36–46 | Recognize and choose | Eye shift, matching detail, hesitation, changed aim |
| 46–55 | Show the cost | Impact and changed state in the same geography |
| 55–60 | Reinterpret the opening | Reaction followed by a clean final silhouette |

For each sentence fill a row in review.csv. Circle verbs. For “handed” show approach, double contact, departure. For “saw” show the eyeline, its target, then a changed expression. For “broke” show the intact surface, a stress line, separation and debris. Give reactions time after the verb. An insert should resolve a specific question.

## 3 · Make a clock before making shots

The study movie is 67 seconds. The scene clock runs to 81. The 21 narration lines have 22 boundaries in timing.py. The 40 cameras have 41 boundaries in film.py. Some shots span words from adjacent lines. The names old and new refer to scene and delivery seconds respectively. Do not feed playback seconds into frame directly.

```python
from timing import np, new, old, nt
from film import frame, starts
j = 135
play = j / 30
scene = np.interp(play, new, old)
k = np.searchsorted(starts, scene, side="right") - 1
u = (scene - starts[k]) / (starts[k+1] - starts[k])
print(play, scene, k+1, u, nt(scene))
rgb = frame(scene)
```

Frame 135 is at 4.50 seconds and lies in setup 02. The zero-based branch is k == 1. u goes from zero toward one within that setup. smooth clamps and uses a cubic ease with zero speed at both ends. Use it for a deliberate reach. Use gravity, a quick rebound and decreasing height for a falling object. Applying the same ease everywhere makes falling metal float.

For a new 60 s movie, fork the folder. A quick exercise keeps 21 beats and the existing 81-second camera clock. Record new lines, choose new strictly increasing delivery boundaries ending at 60 and adjust delays, take and end. Rewrite film.py choreography for the new events. Replace the three hard-coded word arrays in captions.py with timings for the new takes. Retire reused voice slices in master.py. Search for 2010, 67, 81, 21, 22, 40 and 41 across the scripts. Use round(new[-1]*30) for frame count, round(new[-1]*hz) for sample count and len(lines) for beat count. Adjust lab, render_clip, atlas, verify, bed, master, captions, proof times and mix automation together. Do not blindly replace numbers in colours, positions or shader math. If changing the scene clock, retime the cues in world, film and post including the final fade. Existing study audio is for the original timeline only.

## 4 · Learn the render path

| Component | Responsibility | First edit |
|---|---|---|
| Python, NumPy, Pyrr | Motion, poses, matrix multiplication, perspective and clock sampling | Move one target point and compare its screen location |
| ModernGL, EGL, GLSL 330 | Offscreen rasterization and shadow depth | Print the renderer string and render a neutral test |
| OpenCV and Pillow | Pixel operations, subtitles and review sheets | Check the RGB to BGR conversion on the red cloak |
| SciPy and NumPy | Speech trimming, resampling, filters and ducking | Solo the voice at a quiet and loud line |
| FFmpeg and ffprobe | H.264, AAC, stream copying and inspection | Decode the result and check its frame count |

Read the execution path in order. cut.py imports captions.py, which registers the words with post.py. At each j find scene time, call film.frame, build the castle and characters, then call world.render. The depth pass renders from the light, followed by the camera pass with shadow lookup. The framebuffer is flipped vertically on readback. RGB becomes BGR once. Post adds glow, particles, vignette, text and flash. FFmpeg receives raw bgr24 bytes. Sending console output into those bytes corrupts the stream.

On Linux a working EGL context may report llvmpipe, a CPU renderer. This project can run that way. A CUDA device appearing in nvidia-smi alone proves nothing about OpenGL. If EGL fails, verify the Mesa libraries and try LIBGL_ALWAYS_SOFTWARE=1 before Python starts. A notebook can run the same shell steps with its current directory set to this folder. Save completed parts to persistent storage between sessions. A key, Colab Pro, MCP, Blender, Remotion and a video-generation service are all optional for this engine.

## 5 · Model objects and direct hands

world.py defines a right-handed stage with y up. Most front views look from positive z toward the origin. T builds a homogeneous transform. P @ T(...) expresses a child in the parent frame. Applying translation before a rotation changes the pivot. A forearm should pivot about an elbow. Never accumulate transforms from the previous rendered frame. Every pose should be recoverable at an arbitrary time.

ob(parent, mesh, hex, x, y, z, X, Y, Z, material) adds an instance. The uppercase values scale the primitive, often corresponding to half extents. Use e for a softened box, b for a sharper box, o for an ellipsoid, cyl for a cylinder, ring for a torus. line places a segment between endpoints. tri fills a custom triangle. Geometry shares buffers by mesh type. Each instance packs a matrix and a tint with material flag. The allocated capacity is 5,000 instances per mesh. Increase the reserve or reduce repetitions if a dense garden exceeds it.

![Transfer with a new prop](lesson.jpg)

Run `python lesson.py`. Open lantern.jpg and compare it with lesson.jpg in this guide. The lantern is built once per frame under one root. A glowing core, two caps, four bars and a ring travel together. The giver is now the guard and the receiver is the girl. Read pose in lesson.py. The key equation is `wrist = rest + (grip - rest) * contact`. Each contact rises or falls independently. human maps world-space grips through the inverse actor matrix. The elbow is approximate. If a wrist floats, move its socket. If the arm stretches, shorten the distance between actors and retest from the side.

In film.py the king lifts during u = 0–0.18, offers during 0.115–0.545, the guard receives during 0.31–0.54 and the king withdraws during 0.59–0.86. The guard settles through 0.98. The shared interval is small. Inspect frames 123–127 rather than trusting a single thumbnail. The guard bows as he accepts the weight. The following cut shows him wearing it. The actual placement on his head is implied.

Exercise. Change the lantern into a sealed letter. Give it a red wax disc and one folded corner. Rotate the letter root and transform both hand sockets with it. Add a moment when the giver pulls back, then commits. Make the recipient look at the seal before looking up. Reuse the exact same seal in a later close-up. Test at u = 0, .25, .48, .55, .7, .9 and 1. If both hands let go at the same time, fix the phase ordering first.

## 6 · Run the lens experiment

![Three lenses compared](lenses.jpg)

Rows show vertical fields of view of 38°, 50° and 62° with the same camera path. The top row loses part of the king at the left edge. The bottom row gives the paving and greenery too much attention. The middle row keeps the hands readable and the king's empty hands visible. This is a controlled comparison. Change one variable at a time. Rerender with `python lab.py own.jpg --compare`. That switch affects the crown camera only. To test another setup expose its FOV in film.py and vary its eye or target separately. To inspect any five playback times without captions run `python lab.py clean.jpg 2.8 3.4 4.1 4.5 5.1 --clean`.

A camera has a job. Use a two-shot to prove a transfer, a low wide to establish authority, an insert for recognition and a close-up for the consequence. cam(x,y,z,h,f,X,Z) looks from the first three coordinates toward (X,h,Z) with field f. As the crown descends, lower the target with it. A camera that follows every tremor makes a heavy object feel weightless. Preserve screen direction until the archer deliberately reverses it.

In the first group takeoff test the camera retreated through scenery near 58.5 seconds. The beginning and end looked fine. Reducing the z travel from 3.52 to 1.12 units kept the view clear. This is why five poses are a minimum. For fast action render all frames and step across the cut. Review the exported image with particles and captions turned on.

## 7 · Performance and continuity

Give the guard an intention before moving a joint. On recognition try two frames of eye lead, four frames of head turn, a brief still breath, then shoulder movement. These are starting values at 30 fps. Look at the result at normal speed. A pause can outperform extra motion. Vary blink timing across people. Protect contact and reveal moments from accidental blinks. Restrain the king and let the guard's posture absorb the order. Let his final smile start after the audience can identify the wings.

In human, tilt and yaw drive the head, blink compresses the eye, smile changes the brows and lip corners, aim controls bow tension and wing scales the wings. The actor uses procedural shapes and a few mouth poses. There is no full phoneme solver. For visible dialogue, mark closed lips for M/B/P, narrow rounded vowels, and open stressed vowels in a small time curve. Keep narration off the lips of a silent listener. Check every extreme pose in profile for intersections.

Before export, make a continuity ledger for cloak colour, ring position, handedness, crown ownership, bow state, snow and sky. A crown worn by the king in a flashback can be correct even after the opening transfer. Establish time changes with a consistent palette. A prop disappearing mid-action is a different problem. Use one transform and one visibility condition.

## 8 · Light, material and environment

The environment is a layered set. The ground carries the weight. Low walls establish scale. Bushes and flowers flank the walking lane. Secondary towers give the skyline a rhythm. Mountains soften into distance. The panorama provides cloud texture. Keep the actor outline clear by viewing the scene as a small dark silhouette. Layout is cached by warm/cold state. If you add animated trees, cache roots and animate the branches outside the static cache. A time expression inside cached geometry runs only when the layout is created.

The shader reads the fourth tint component as a material selector. It does not control opacity. Use −1 for the sky, about −0.25 for cloth, 0 for ordinary diffuse parts, 0.6–1 for shiny trim, 2 for emissive accents, 3 for stone and 4 for moss. The material code uses local coordinates for fabric thread and folds. The sky maps a view ray to a photographic panorama. The clock drifts the lookup horizontally. The sky is a panorama, the cloth is procedural and the shadows come from a depth texture. Do not describe these as physical cloud simulation, cloth dynamics or path tracing.

Check metal at grazing angles. If the crown turns white, reduce its specular gain before darkening faces globally. If a face disappears in shadow, change its angle or fill light and check the eye whites. If the ground seems to slide, use world-space texture coordinates for stationary architecture. Shadow acne needs inspection of depth bias and light bounds. Too much bias leaves feet floating. Protect the girl's red cloak against the snow, save ember colours for danger, and make the final blue sky feel open.

post.py combines a small bright-pass blur, colour offsets, deterministic particles, a vignette, caption bitmaps and brief flashes. Stagger secondary movement. Keep drifting snow off pupils. Check highlights after the flash. If adapting to photosensitivity requirements reduce or remove the flash list and inspect the result. Keep the font license. Recheck long words and bottom UI overlap on a real phone.

## 9 · Charon and the mix

The archive includes take0.wav and read7.wav, the original spoken takes, plus fx.wav. master.py uses the first seven lines from take0 and the remaining fourteen from read7. guide/voice.csv records source in/out, target entry and speed. The default run copies the already mixed AAC track from study.mp4. No request goes to Google. To practice rebuilding the voice and effects locally run the commands below in a scratch copy.

```bash
python master.py
ffmpeg -v error -i charonMix.wav -c:a aac -b:a 192k clean.m4a
bash run.sh clean.m4a fresh.mp4
```

For an authorized music file, audition the actual performance first. Listen for space under the opening consonants, choose a section by ear, and trim with a short fade. Export exactly 67 seconds of stereo signed 16-bit PCM at 48 kHz. The example assumes a preselected local bed starting at zero. It pads short files with silence. Check the tail and adjust the edit as needed.

```bash
ffmpeg -i cleared.wav -af 'aresample=48000,apad,atrim=end_sample=3216000,afade=t=in:d=0.5,afade=t=out:st=65:d=2' -ac 2 -c:a pcm_s16le ready.wav
python master.py ready.wav
ffmpeg -i charonMix.wav -af ebur128=peak=true -f null -
ffmpeg -i charonMix.wav -af 'pan=mono|c0=0.5*c0+0.5*c1,highpass=f=180,lowpass=f=7000' phone.wav
```

master imports bed, which creates a silent or supplied stereo backing and a timed effects track. It resamples the 24 kHz voices to 48 kHz, preserves a little leading and trailing air, adjusts speed when needed, high-passes at 75 Hz and tapers the boundaries. A 10 ms RMS envelope extends and smooths speech activity. The bed multiplier moves from .57 in gaps toward .24 during speech, about 7.5 dB down before scene automation. The music also loses some 400–4200 Hz energy to leave room for consonants. The printout compares active speech and music RMS. Start with speech roughly 12–18 dB above backing during lines, then listen quietly in mono. Adjust music gain if words disappear. Check the encoded file for peaks, aim for a little headroom such as −1 dBTP, and back off gain if needed. A soft clipper cannot guarantee a true peak ceiling. Re-encode the new mix to AAC before passing it to run.sh.

**Optional voice API.** Use built-in Charon when available. Otherwise acting.py reads GEMINI_API_KEY from a private environment variable. A person must provision access. Keep secrets out of chat, prompts, files, logs and version control. The client lists models with no arguments. With a model ID it posts JSON to Google's generateContent endpoint, requests AUDIO with Charon, decodes inline base64 and writes 24 kHz mono PCM. Confirm the model's format and availability against [Google's speech guide](https://ai.google.dev/gemini-api/docs/speech-generation). The model list can change. Calls may cost money. The following example uses the bare ID returned after removing models/.

```bash
python acting.py
python acting.py "$TTS_MODEL" 0 7
mv build/read0.wav build/opening-A.wav
```

The last index is exclusive. A second take with the same start index overwrites the earlier output unless renamed. For new performances edit the direction in acting.py first. Record one controlled version, one with a caught breath before recognition and one with restrained awe at the end. Compare the actual words and breaths. Reject dropped syllables, spoken directions or invented words. Re-mark times for every new take. Changing just the WAV filename leaves the old cuts inside the new words. If the API returns 403 check access, 429 check quota, and on an unsupported model list available TTS models again. The optional live API was not needed to build this kit.

## 10 · Release checklist

1. **Storyboard.** Run proof.sh with a fresh revision name. Open every output. Record actual filenames and decisions. Never invent a rendered variant. Test pre-contact, contact, release and the next cut. One good midpoint cannot certify motion.
2. **Motion.** Use `python render_clip.py 48 53 strike.mp4`. Look at the turn, trajectory, shadow and crown in real time and at half speed. The clip renderer rounds endpoints to the nearest frame. Inspect the full movie too, because the clip has no audio.
3. **Captions.** captions.py estimates word durations from length except for three hand-timed lines. For a replacement performance mark the first audible consonant of each word, then add the end time. Store N+1 increasing boundaries for N words relative to onset(i). A zip of unequal arrays silently drops words. Compare the final caption to the actual final syllable and check the next shot for carryover.
4. **Cache.** cut.py uses 150 frames per chunk. Frame 1755 belongs to parts/1650.mp4. Move that file out of parts before rebuilding that shot. For a cross-boundary change move both affected chunks. For material, camera-clock, font or global lighting edits move the entire folder aside. A second process in the same folder can corrupt temp.mp4. Keep separate revision directories.
5. **Build.** Frame delivery uses H.264 CRF 16, yuv420p, BT.709 flags and 30 fps. run.sh joins the chunks without another picture encode, copies the AAC and moves MP4 metadata to the beginning. If a player shows a silent file, check the source audio stream with ffprobe. A successful render log alone is insufficient.
6. **Verification.** Run both modes of verify.py. The geometry test checks nonblank midpoints. It cannot catch a hand missing a prop. Decode all frames, inspect the first and last, watch the final file without captions if possible and listen on a small speaker. Compare the 67-second stream durations. Use check.sh to compare audio hashes when preserving the same mix. Record any remaining problems.
7. **Delivery.** Include a playable master, code, exact dependencies, license notices, approved samples and review log. Keep private references and credentials separate. Use a release for the large movie. Verify downloaded bytes against the published SHA-256 values. Never report a private mix as publicly included.

To regenerate the atlas in a *copy* of the workshop, run `python atlas.py path/to/full.mp4` and then `python viewer.py`. The atlas assumes the same clock, 40 setups and 2,010 frames. It overwrites the guide samples. Update the directions, viewer constants, voice sheet and study copy when changing the story.

### Final exam

Build five seconds where the girl offers the lantern, hesitates, and the guard protects the flame with a gloved hand. The light must change the nearby metal. Use a distance-based warm term in material.glsl with a world-space lantern uniform set before render. Move the lantern and its light together. Render three options from different heights. Choose the one where the audience can see the hesitation and the glove without dialogue. Show the rejected versions, the revised motion, and a sentence explaining what the viewer can infer. That is the standard to apply to the next minute of film.
