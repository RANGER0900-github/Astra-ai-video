# The Bell of North Tower
## A production guide for the next filmmaker or AI agent

![The crown, gift, dragon, decision and release](docs/cover.jpg)

The critical edit happens between two close-ups. At 22.57 seconds, a girl lifts a bell. At 41.50 seconds, the same bell hangs below a dragon’s jaw. A viewer who recognizes it can predict the guard’s decision before he turns. That is the test for this entire production. If the red cloak, orchestral swell or captions distract from the second bell, simplify the shot.

This guide records the actual implementation and the choices that led to it. It also identifies weak spots worth changing in a subsequent film. Open [the complete script](lines.json), [the shot atlas](docs/atlas.jpg) and [the final cut](films/North-Tower-Charon.mp4) while reading.

### Navigation

1. [What happened](#1-what-happened)
2. [Reference analysis](#2-reference-analysis)
3. [Story engineering](#3-story-engineering)
4. [Forty shots](#4-forty-shots)
5. [Build and file map](#5-build-and-file-map)
6. [Renderer](#6-renderer)
7. [Characters and performance](#7-characters-and-performance)
8. [Camera and action](#8-camera-and-action)
9. [Editing and captions](#9-editing-and-captions)
10. [Voice direction](#10-voice-direction)
11. [Score and mix](#11-score-and-mix)
12. [Verification and delivery](#12-verification-and-delivery)
13. [How to make the next film](#13-how-to-make-the-next-film)

## 1. What happened

The initial technical question was whether a conversational agent could drive a GPU through Colab. CLI login succeeded, its keyring failed to persist that session, and a read-only Google API check hit a quota-project error. The account showed zero units while the browser could still obtain a free GPU. Those are separate observations. A selectable GPU in a notebook says little about unattended job eligibility. No Colab runtime, remote MCP server, Google Cloud billing project or OpenAI API key was used to render this film.

A vertical fantasy video was supplied as a reference. The first attempt applied color adjustments and an animated end card to those frames. That answered a different brief. The viewer wanted an original production. The recovery was to write a new script and construct every visible character, prop and environment in code. The earlier edit and the reference media are outside this project. The analysis CSV contains measurements only.

The new film had two finished versions.

| Decision | First original release | Final release |
|---|---|---|
| Picture | 1,944 rendered source pictures at 24 fps | 2,010 output frames at 30 fps using revised shot durations |
| Running time | 81 s | 67 s |
| Voice | Sound performance from the fantasy voice catalog | Two Google Gemini Charon performances |
| Music | Original instrumental score generated with Sound | Two passages of the supplied slowed Golden Brown recording |
| Sound design | Timed effects and synthesized movement noise | Effects retimed to the final edit |
| What changed | New story, assets, renderer and motion | The creator approved those visuals, so we retained their geometry and performance |

The time reduction is 14 seconds, or 17.28 percent. A uniform player speed of 81/67 would be about 1.209×. The actual change varies by line. The master runs at normal playback speed.

The film used Python, ModernGL and FFmpeg. Blender, Remotion, HyperFrames and image-to-video generation were discussed as options. None is in the render path. A small custom engine made it possible to reuse a model across scenes, adjust a camera mathematically and render without a dedicated GPU.

## 2. Reference analysis

### Inspect before interpreting

Probe duration, frame rate, time base, geometry, pixel format, channels and audio rate separately. The reference had a 172.767-second picture track and about 172.918 seconds of audio. Multiplying the container length by 30 would overestimate its frame count.

```bash
ffprobe -v error -show_streams -show_format -of json reference.mp4
python tools/analyze.py reference.mp4 my-measurements.csv
ffmpeg -i reference.mp4 -vf 'fps=1/4,scale=126:224,tile=9x5' -frames:v 1 overview.jpg
ffmpeg -ss 00:00:42 -i reference.mp4 -t 2 -vf 'scale=180:320,tile=10x6' -frames:v 1 detail.jpg
```

The broad pass reveals recurring locations and color changes. A second pass uses one picture from the middle of every detected segment. Finally, step through the frames just before and after each important gesture. Listen once with the screen hidden. Note the moment a word, breath or musical accent actually changes what the audience expects. Watch muted and ask whether the decision is still legible.

### How the measurement works

The original scan decoded 5,183 pictures and reduced each to 90 × 160 pixels with an area filter. [The reusable scanner](tools/analyze.py) streams the same representation from FFmpeg. It converts to signed 16-bit integers before subtraction to prevent unsigned wraparound.

```text
D[i] = mean(abs(RGB[i] - RGB[i−1])) across pixels and channels
L[i] = 0.2126 mean(R) + 0.7152 mean(G) + 0.0722 mean(B)
candidate = D[i] > 23 and D[i] is the maximum from i−4 through i+4
```

L is a code-value brightness proxy. It is not scene-linear exposure. The threshold is specific to the scale, material and codec. On the reference the median delta was about 2.09 and the 98th percentile about 31.36. Including frame zero gave 107 candidate segments. [Inspect all measurements](docs/reference-metrics.csv). Local maxima can also indicate flashes or fast pans. The white transition at 2,688 is a good example. For a new reference, inspect several peaks above and below your chosen threshold, manually join flash frames and split missed cuts. On variable-rate footage use actual frame timestamps from ffprobe instead of frame/fps.

### What the observations changed

| Reference frames, starting at zero | Observation | New production decision |
|---|---|---|
| 0–227 | A wedding opens with a public role and a private reaction. The steel visor reduces the face to eyes. | Start with an apparently victorious crown, then cut to an empty courtyard and a tight gaze. |
| 228–975 | A wooden practice prop and the child’s helmet establish character scale. A reaction has space after the fall. | Set eye height with different character scales. Reserve a reaction after the girl speaks. |
| 976–1,688 | Shared activities and a wooden ring compress the relationship. | Give the pair one object that can be identified without dialogue. |
| 1,689–2,018 | The training post holds its place across a change of age and weather. | Keep the tower geometry stable across snow, embers and sunrise. |
| 2,019–2,633 | Seventeen candidate segments cover roughly 20.5 seconds. Reaction shots interrupt combat. | Split drawing the bow, seeing, recognizing, pivoting and releasing into distinct shots. |
| 2,634–2,963 | A bright transition and new armor signal rank. | Use a white flash to cut from a strike to an isolated crown. |
| 2,964–3,986 | Seventeen segments span roughly 34 seconds. Close-ups have longer holds. | Give the second bell an isolated hold before turning. |
| 3,987–4,629 | The wedding returns with more information. A slight nod changes everything. | Return to the opening eyes after the wings appear. |
| 4,630–5,182 | Departure and a command leave a question open. | End on the narrator realizing the transformation includes him. |

An image can suggest beveled edges, shallow focus or rough metal. It cannot establish the source application or recover the original rigs. The implementation below is an independent interpretation. Its distance fog, stylized reflections and hard-edged geometry are deliberate simplifications.

## 3. Story engineering

Write one sentence per change of belief. Then decide whether the audience learns it through dialogue, action or an object. A good test is to remove one sentence. If the exact same information survives in the image, that line is a candidate for a pause.

| Beat | What the audience believes | What changes it |
|---|---|---|
| Hook | A knight killed a dragon and inherited power. | His kingdom is empty. What did victory cost? |
| Relationship | A girl trusts a particular guard. | He never pressed her for a name. She gives him a way to call her. |
| Order | Obedience means firing at a threat. | The familiar gift appears on the target. |
| Choice | The arrow will kill the creature. | He pivots and shoots the king’s shadow. |
| Consequence | A falling crown means the king has lost power. | The people have wings. The empty courtyard acquires a second meaning. |
| Last reversal | The guard is the sole exception. | Something tears through his armor. |

The opening is unreliable narration. The images never establish a dead dragon. The story implies that the king’s shadow binds the people, but it does not explain the magic or prove the girl and dragon are identical. The guard is never shown ringing the bell. These are real continuity questions. A longer version could show the king stepping into a shadow that moves independently, or have the guard ring the bell before the dragon arrives. Either requires a new shot and a corresponding edit decision.

The color system supports recognition. The cloak is red against cool blue. Gold identifies both the crown and the bell. One is a reward for obedience and the other stands for trust. The guard’s turquoise jewel keeps the chest readable in a close-up. The final wing membranes repeat the cloak color.

## 4. Forty shots

![One actual output frame from each camera setup](docs/atlas.jpg)

All times below are seconds. Camera clock means the original 81-second timeline that drives the rigs. Final time is the first included output frame through the next shot boundary, rounded for display. Output indices are zero-based and inclusive. The shot labels are one-based. Subtract one to find the branch called k in film.py. Because of nearest-frame sampling, a displayed cut may occur slightly before or after the ideal timing anchor.

| Shot | Camera clock | Final clock | Frames | Direction |
|---:|---:|---:|---:|---|
| 01 | 0.00–2.75 | 0.00–2.67 | 0–79 | Hold low. Let the incoming dragon and the bell share the first image. |
| 02 | 2.75–5.50 | 2.67–5.30 | 80–158 | Make the crown larger than the guard’s expression. Sell the false victory. |
| 03 | 5.50–7.75 | 5.30–7.27 | 159–217 | A high retreat exposes the empty courtyard. |
| 04 | 7.75–10.00 | 7.27–9.23 | 218–276 | Push toward the eyes. The audience should start doubting the claim. |
| 05 | 10.00–13.70 | 9.23–12.30 | 277–368 | Trade the purple sky for cold blue. Introduce the red silhouette. |
| 06 | 13.70–16.10 | 12.30–14.33 | 369–429 | Let her cross the snowy paving while the guard stays planted. |
| 07 | 16.10–19.00 | 14.33–16.73 | 430–501 | Isolate her tilted face. Play familiarity before either character speaks. |
| 08 | 19.00–21.60 | 16.73–18.93 | 502–567 | Reverse onto the guard. Keep the same eyeline. |
| 09 | 21.60–23.50 | 18.93–20.50 | 568–614 | Return to both bodies to establish their distance. |
| 10 | 23.50–26.10 | 20.50–22.57 | 615–676 | Lift the hands and let the bell clear the red cloak. |
| 11 | 26.10–28.00 | 22.57–24.03 | 677–720 | Fill the frame with the bell. Remember the highlight for shot 24. |
| 12 | 28.00–30.10 | 24.03–25.77 | 721–772 | Let the girl own the quoted invitation. |
| 13 | 30.10–32.50 | 25.77–27.73 | 773–831 | Hold the guard’s reaction instead of cutting to another speaker. |
| 14 | 32.50–33.65 | 27.73–28.80 | 832–863 | Start with the guard looking up. Switch snow to sparks. |
| 15 | 33.65–35.00 | 28.80–30.03 | 864–900 | Reveal the distance to the incoming wings. |
| 16 | 35.00–37.00 | 30.03–31.70 | 901–950 | Close the distance as the wings beat. |
| 17 | 37.00–38.50 | 31.70–32.97 | 951–988 | Show the dragon’s face before identifying the necklace. |
| 18 | 38.50–40.50 | 32.97–34.60 | 989–1037 | Frame the king from below. Let his shoulders dominate the horizon. |
| 19 | 40.50–42.00 | 34.60–35.83 | 1038–1074 | Raise attention to the crown before the command. |
| 20 | 42.00–43.75 | 35.83–37.30 | 1075–1118 | Cut tight on the brows for the one-word order. |
| 21 | 43.75–45.35 | 37.30–38.70 | 1119–1160 | Show string tension from the side. |
| 22 | 45.35–46.50 | 38.70–39.67 | 1161–1189 | Turn toward the front so the bow overlaps his face. |
| 23 | 46.50–49.00 | 39.67–41.50 | 1190–1244 | Hold on the guard searching the sky. |
| 24 | 49.00–51.40 | 41.50–43.43 | 1245–1302 | Return to the same bell geometry. Let the viewer make the connection. |
| 25 | 51.40–53.85 | 43.43–45.37 | 1303–1360 | Use the vertical bow as a divider across his gaze. |
| 26 | 53.85–55.35 | 45.37–46.57 | 1361–1396 | Rotate the archer nearly half a turn. Keep his planted feet as the pivot. |
| 27 | 55.35–56.50 | 46.57–47.47 | 1397–1423 | Re-establish which direction he now faces. |
| 28 | 56.50–57.55 | 47.47–48.37 | 1424–1450 | Sight along the weapon before the release. |
| 29 | 57.55–59.00 | 48.37–49.50 | 1451–1484 | Track the arrow toward the floor in front of the king. |
| 30 | 59.00–61.00 | 49.50–51.13 | 1485–1533 | Hold low on the pierced shadow to show the target. |
| 31 | 61.00–62.50 | 51.13–52.33 | 1534–1569 | Flash into an isolated falling crown. |
| 32 | 62.50–64.00 | 52.33–53.57 | 1570–1606 | Keep the ground line visible for the last bounce. |
| 33 | 64.00–66.30 | 53.57–55.40 | 1607–1661 | Repeat the courtyard with a centered group of three. |
| 34 | 66.30–68.50 | 55.40–57.10 | 1662–1712 | Isolate the face already associated with the bell. |
| 35 | 68.50–70.50 | 57.10–58.73 | 1713–1761 | Open all three wing silhouettes with staggered timing. |
| 36 | 70.50–72.00 | 58.73–59.93 | 1762–1797 | Follow the figures upward as the ground drops away. |
| 37 | 72.00–75.00 | 59.93–62.30 | 1798–1868 | Return to the guard’s bowed head. Give the line room. |
| 38 | 75.00–76.70 | 62.30–63.63 | 1869–1908 | Push into the chest plate where he feels the change. |
| 39 | 76.70–79.00 | 63.63–65.43 | 1909–1962 | Pull back within the parapet to leave room for both wings. |
| 40 | 79.00–81.00 | 65.43–67.00 | 1963–2009 | Finish on the same eyes from the opening. Fade through the last breath. |

## 5. Build and file map

[README.md](README.md) contains the install commands. A Linux system with Mesa can use software rasterization. The production workspace had roughly two CPU cores of quota and 8 GiB of memory. Python was 3.12.14 and FFmpeg was 7.1.5. Versions of ModernGL, glcontext, Pyrr, Pillow, OpenCV, NumPy and SciPy are pinned in [requirements.txt](requirements.txt). In a machine with no window system, check EGL directly.

```bash
python -c "import moderngl as m; c=m.create_standalone_context(backend='egl'); print(c.info['GL_RENDERER'])"
ffmpeg -hide_banner -encoders | grep libx264
ffmpeg -hide_banner -filters | grep -E 'atempo|alimiter|ebur128'
# On Mesa systems without a usable hardware driver
LIBGL_ALWAYS_SOFTWARE=1 LP_NUM_THREADS=2 bash build.sh smoke
```

Follow the data in this order. Importing world.py creates the graphics context. Importing bed.py writes intermediate audio. The scripts are production entry points with side effects. Do not import them for casual metadata inspection.

| Path | Inputs and responsibility | Outputs |
|---|---|---|
| [world.py](world.py) | Primitive surfaces, transforms, scene assembly, two GL passes | RGB array per camera |
| [film.py](film.py) | Script, camera times, casts, motion curves | frame(t) or 40 midpoint JPEGs when run directly |
| [draw.py](draw.py) | Calls frame(i/24) | raw/0000.jpg through raw/1943.jpg |
| [post.py](post.py) | Weather, glow, vignetting, captions and flashes | Processed BGR frames |
| [timing.py](timing.py) | Old and new time anchors, first take marks, delays | Conversion functions |
| [cut.py](cut.py), [recut.sh](recut.sh) | Map output time to source image and add new captions | recut.mp4 with no audio |
| [charon.py](charon.py), [acting.py](acting.py) | Optional Google TTS requests | Audition files under build/ |
| [cues.py](cues.py) | Mono speech WAV | Candidate pause intervals on stdout |
| [bed.py](bed.py) | Supplied recording and generated effects | bed.wav, sounds.wav |
| [master.py](master.py) | Two voice takes, bed, effects, envelope | charonMix.wav |
| [build.sh](build.sh) | Orchestration, muxing and peak control | build/North-Tower-Charon.mp4 |
| [mix.py](mix.py), [encode.sh](encode.sh), [deliver.sh](deliver.sh) | First narrator, score, effects and original edit | build/North-Tower.mp4 |
| [tools/atlas.py](tools/atlas.py) | Final movie, timeline and [direction notes](docs/beats.txt) | Storyboard and CSVs |
| [tools/verify.py](tools/verify.py) | Probe, decoder, optional renders | Exit status and test results |

To learn the system in ten minutes, run the smoke test, run film.py, open p10.jpg and p23.jpg and find the two bell calls. Then compare their raw renders to shots 11 and 24 in the atlas. This reveals exactly which elements were added after the 3D engine. To test a new camera without rendering the film, change its coordinates and run this snippet at the repository root.

```python
from film import frame
from PIL import Image
for t in [49.05, 50.2, 51.36]:
    Image.fromarray(frame(t)).save(f"camera-{t}.png")
```

The engine assumes one caller at a time. Per-mesh instance lists are cleared after a successful draw. A failed frame can leave partially filled lists. Restart the Python process after a render exception. If using multiple workers, give each process a separate EGL context and a disjoint frame range.

## 6. Renderer

### Geometry and transforms

Start with a small vocabulary. The rounded boxes define the style. A rigid knight, skirt and shoulder plate share a surface family, which makes it easier to judge proportions across a scene. The renderer builds the meshes once and supplies transforms and colors for each visible copy.

- Box codes c, b and e have bevel parameters of 0.01, 0.12 and 0.32 on a unit half-extent. For each face sample a small grid near the outer border. Clamp each vertex p to the inner cube q. Normalize p−q to obtain the outward normal. Move back to q + radius × normal. Connect every adjacent four corners as two triangles. This gives highlights along the narrow edges even on a still character.
- The sphere, cone, cylinder and ring use 16 azimuth divisions. The sphere has 10 latitude steps. The ring has six steps across the tube with major radius 0.88 and minor radius 0.12. The coarse contour makes small bright props legible without importing meshes.
- The triangle helper maps a unit triangle to three given positions. Its first two matrix columns are the edge vectors. The third is their cross product. The wing surfaces use it for individual colored panels. Avoid collinear points because the normal matrix needs an inverse.
- World Y points up. A neutral character faces positive Z. Matrix T takes position, rotations a, b, c in radians and uniform scale s. The upper-left block corresponds to Rz × Ry × Rx times s. Multiply parent by child. With local column vectors, the child operation acts first. The object helper ob applies the final XYZ half-extents. A width parameter of 0.42 produces a width of 0.84 before inherited scaling.
- A line is a local Y-aligned solid centered between two points. Half its length is half the Euclidean distance. Orient it with atan2 of horizontal distance against vertical separation, then atan2 of X against Z. This builds arms, wing bones, the bow and necklace from endpoints. Avoid zero-length bones.

Example of a prop and its parent space, using the actual helper names.

```python
from world import T, ob, bell, gold
hand_space = T(1.0, 1.25, 0, b=-1.14, s=0.9)
ob(hand_space, "b", gold, 0, 0.2, 0, 0.04, 0.04, 0.04, 1)
bell(hand_space @ T(0, 0, 0, c=0.1))
# Issue render(...) after all actors have appended their geometry.
```

### Draw calls and light

Each static vertex contains position and normal, six 32-bit floats. Each instance carries a transposed 4 × 4 model transform and four tint values, 80 bytes. A buffer per geometry type reserves room for 5,000 instances. The instance attributes advance once per object. If you add a forest and exceed the reserve, estimate instance counts first, then grow the affected buffers or batch the draw calls.

1. Assemble the visible world, drawing the sets before the characters. The draw helpers append instance records.
2. Put the light 15 units from the camera target along normalized (−4, 6, 4). Draw into a 1,024 × 1,024 depth texture with orthographic bounds of ±5, near 0.1 and far 40. Focusing the shadow map on the action spends precision on faces and hands.
3. Build the view with Pyrr look_at and a perspective projection at aspect 720/1280, near 0.045 and far 130. The shader uses the inverse transpose of the model’s 3 × 3 block to keep normals correct under nonuniform scale.
4. Convert light-space coordinates into depth-texture space. Sample with a 0.003 bias and treat samples near the map boundary as lit. Increasing the bias can suppress speckles but makes contact shadows float. Test under the fringe and below the chin.
5. Calculate a cool ambient term, an upward-facing contribution, warm diffuse lighting, a half-vector highlight raised to power 30 and a grazing rim proportional to the cube of 1−|N·V|. A sine term on normal direction imitates reflection bands on metal. The fourth tint component controls this material response. Values above 1.5 bypass the normal lighting for glowing details. Values below −0.5 select sky shading.
6. Blend toward the horizon color over a smooth distance range of 5 to 36 units. A faint screen-space grain breaks up flat areas. The shader is an artistic approximation in display-like values. There is no traced global illumination, physical refraction or simulated depth of field.
7. Read back RGB, reverse the lower-left framebuffer origin vertically and convert to BGR only at the OpenCV boundary. Red and blue swapping is a useful diagnostic if the cloak turns blue.

### The set

Castle geometry is deterministic. The tile colors and towers use a fresh seeded random generator with seed 33 each frame. Stagger the floor rows by half a tile, leave narrow seams, and place alternating battlements behind the actors. Four posts supply banners, gold bands and torch accents. The 22 distant towers follow a spiral-like distribution. Their increasing radius and bright window slits provide parallax. The sky is a 64-unit enclosing sphere with a vertical color gradient.

A fixed seed prevents tower heights from jumping when camera time changes. A seeded generator whose state advances independently on every frame would cause a different castle each time. For new scenery, separate random layout from continuous motion. A torch can flicker with time. Its bracket should remain bolted to the wall.

## 7. Characters and performance

The cast uses rigid pieces with procedural joints. There are no external model files or Blender armatures. The human function accepts a parent transform, character identifier, time and performance controls. A cost-effective way to learn the rig is to render the same frame several times with one control changed.

| Control | Effect | Look for |
|---|---|---|
| tilt, yaw | Rotate the head around its neck pivot near local Y 1.81 | Eye direction relative to a partner |
| hand | Move elbow and wrist endpoints toward an offering pose | Bell clearing the knuckles |
| aim | Negative disables the bow. Zero to one pulls the string. | Wrist contact and string tension |
| blink | Compress eye components and move the lid line | Closed-eye frame and catchlight disappearance |
| smile | Adjust brow pitch and mouth endpoint height | Whether the emotion reads at thumbnail size |
| wing | Scale a wing assembly behind the upper body | Tip clearance and attachment through the back |

The two leg centers are ±0.192 from the root. A small breathing offset of 0.014 sin(3t) affects the upper body. The girl scales to 90 percent of the adult rig for the meeting. Her legs alternate around a hip pivot, with a vertical bounce during the approach. The feet can slide because the walk is analytic. For tighter foot contact, store a planted world-space foot position on touchdown, solve the knee triangle from hip to ankle, and release the constraint on toe-off.

The head is a beveled box. The face is assembled in depth order from a dark outline, sclera, colored iris, pupil, two catchlights, lashes, brows and separate mouth strokes. Horizontal pupil movement is small enough to remain inside the whites. A periodic blink peaks roughly every 3.79 seconds. In a dialogue-heavy sequel, author blinks around thought changes and stagger them between characters. The current narrator speaks over the action. The characters have no phoneme-driven mouth animation.

The crown has a gold cylinder, ten radial points with alternating height and red stones. The bell has a dome, flared cone, lip, clapper, loop and rotated highlight. Both the gift and the necklace call the same bell function. Changing the prop in one place updates both shots. That identity matters more than adding ornate surface detail.

The dragon tail is a row of ten progressively smaller masses with a phase offset down the chain. The head has a slower turn and pitch. Horns, paired bright eyes, narrow pupils and teeth make the head readable from a small screen. Each wing has a thick inner strut, a long leading edge and scalloped membrane triangles. Left and right constructions use mirrored signs. The root beat contains a 0.26-radian sinusoid at 5 radians per second. Flight is choreographed. No aerodynamic solver or cloth simulation runs in this scene.

## 8. Camera and action

In film.py the starts array holds 41 camera boundaries, including the exclusive end. At time t, choose the last boundary at or before t. Divide elapsed shot time by shot length to obtain u. A clamped cubic smoothstep v = u²(3−2u) slows the start and stop of an action. Use global time for a continuing motion, and u for a camera move that should start on the cut. Resetting wing phase on each camera switch creates visible jumps.

The helper cam(x,y,z,h,f,X,Z) returns the eye, focus point (X,h,Z) and vertical field of view f in degrees. Keep a focal object’s screen position stable when changing FOV. Move the camera to change perspective. A tighter FOV from the same point only changes framing. Judge spacing on the narrow horizontal axis because the image is 9:16.

Three examples are worth recreating before extending the film.

1. **The handoff.** Stage the two bodies roughly two units apart and turn each inward. The girl’s approach ends before she raises the bell. Drive hand lift with smoothstep over 1.75 seconds starting at 23.6 on the camera clock. Parent the bell to the same local character transform, adding a small angular swing. Check the exact image where the bell first separates from her costume.
2. **The pivot.** The bow has two curved limbs made from six segments on each side. A string runs from each tip to the drawn position. The pull advances over 1.83 seconds. The planted archer rotates about 2.98 radians over 1.75 seconds starting at 54. A new camera re-establishes his facing. The arrow travels on an authored curve, approaching a deliberately flattened dark oval. The oval represents a story target and is independent of real-time shadows. The crown follows a descending quadratic and a decaying absolute sine on the floor.
3. **The reveal.** The center figure starts growing wings before the two flanking figures. The offset is 0.45 seconds and the growth lasts 0.99 seconds. Upward travel accelerates after camera time 69. The guard’s own change begins at 76.64 and spans 1.54 seconds. The last pullback used z = 4.7 + 3.17v. The earlier 5.5 coefficient put scenery between lens and face. Midpoint checks alone missed that problem. Always inspect the last few frames before a cut.

## 9. Editing and captions

Keep the camera, delivery and voice clocks distinct. The first clock drives gestures and environmental motion. The second sets presentation time. The third measures a specific recorded performance. Converting among them is what lets the film change pace without forcing the narrator to sound rushed.

For every output frame j, compute the following.

```python
t = j / 30
u = np.interp(t, new, old)
i = min(1943, round(u * 24))
image = cv2.imread(f"raw/{i:04d}.jpg")
output = post.post(image, u, t)
```

The inverse direction, nt(x) = interp(x, old, new), moves an authored effect onto the new timeline. For example, a sound attached to the original crown bounce at 62.42 s belongs at about 52.28 s in the new cut. A command-line global speed change would place that effect elsewhere.

The [full conform table](docs/conform.csv) links 2,010 output indices to 1,930 unique source indices. There are 80 repeated samples and 14 unused originals. This is nearest-frame retiming. For smoother motion in a future release render frame(u) directly at each new sample and then call the same post stage. Avoid blending across hard edits. Check original frame numbering whenever a shot starts on a fractional frame.

### Compositing order

1. Downsample to 120 × 214. Subtract 158 with saturated arithmetic, blur at sigma 3 using a 13 × 13 kernel, enlarge and combine with the base at weights 0.36 and 0.92. This inexpensive glow isolates the brightest surfaces.
2. Adjust the blue and red channels for cool and warm sequences. OpenCV uses BGR ordering. Between camera times 10 and 32.5 the scene has blue snow. Between 32.5 and 61 the particles rise as sparks.
3. The particle seed is 14. Up to 180 ellipses move with phase, lateral oscillation and a speed based on a depth-like random factor. Thin out the center to protect faces. These particles are a screen-space compositing layer. The people, dragon and set are rasterized 3D geometry.
4. Apply a radial edge darkening based on normalized x² + y². The maximum reduction is approximately 34 percent. Apply it before typography for consistent text contrast.
5. Draw one caption at a time in Fredoka with weight 690. A 680 × 130 transparent image begins at pixel (20,860). Its visual center is close to 72 percent of frame height. Outline strokes are six pixels. The pop sizes are 58, 66, 63 and 61 pixels. Red marks threat, gold identifies selected story words, cream carries connective words. Watch a phone-sized export with app controls visible before deciding the safe area.
6. Add short flash envelopes at camera times 10, 32.5, 57.55, 61, 68.5 and 77.16. Each falls off linearly within 0.29 seconds of its peak. Fade the picture after camera time 80. Review or remove bright flashes for sensitive audiences.

### Word timing

The first cut uses line intervals in lines.json. The second cut clears those captions and assigns each word a share of a sentence with weight length^0.69 + 0.45, ignoring trailing commas and periods. It uses manual boundaries for zero-based lines 0, 6 and 13. The first caption at frame zero would reveal the opening before the first breath, so the first onset is delayed 0.33 seconds.

The duration helper uses the first take even for later phrases whose audio came from the second take. The result is approximate word sync. This is a known constraint in the shipped film. To improve it, measure timestamps against the assembled narration, move them by the same factors as any tempo edits, and use each word’s actual onset in cut.py. Check the words around pauses, particularly “Shoot”, “bell” and “wings”. When changing the script, remove the three hard-coded special cases or replace them with one more boundary than the new word count.

## 10. Voice direction

The first release used a Sound VoiceCaster audition selected for low-register fantasy narration. The first script had 21 timed lines, with pauses reserved for picture changes. A dry 81-second recording became speech.wav. The score was generated separately so its level could change without altering breaths or consonants.

For the revision the creator requested Google Gemini’s Charon voice. The actual successful model was gemini-2.5-flash-preview-tts. The REST calls request AUDIO, one prebuilt voice named Charon and English performance instructions. The returned inline Base64 data was decoded as little-endian signed 16-bit mono PCM at 24 kHz and wrapped as WAV. Check the provider’s returned format when changing models. The files are included, so there is no need to request new speech just to rebuild the film.

| Source | Performance | Edit decision |
|---|---|---|
| take0.wav | A young guard speaking privately, carrying guilt, warmth and restraint. Separate paragraphs leave editorial space. | Use lines 1–7 for the opening through the girl’s invitation. |
| Rejected long take | Attractive soft opening followed by a long gap and almost entirely silent tail. | Reject. A valid WAV header and length do not imply a usable performance. |
| Alternate model test | The response contained no usable speech part. | Do not silently substitute a different speaker or attempt to decode a missing field. |
| read7.wav | A shorter, connected performance of the crisis through the last line. | Use lines 8–21. The intake of breath and urgency arrive with the color change at the dragon reveal. |

The decisive direction was to give the actor someone to speak to. The guard is telling a trusted friend what he did. A sentence about the girl needs affection. The command interrupts the rhythm. The discovery should pull the volume inward. The last line carries surprise, rather than a trailer-style declaration. The same speaker quotes the girl and the king. There are no independent speaking roles or lip-sync tracks.

The successful second direction appears in [acting.py](acting.py). It requests a close, natural delivery, fear in the breath, sharp emphasis on the command, a stunned whisper at the bell and a shaky smile at the end. Direction is an intention. Listen to the actual result before labeling it a shout or whisper.

### Optional new takes

A new call sends the selected script to Google and may use paid quota. The configured provider may retire preview models. The scripts use the environment variable GEMINI_API_KEY. Keep it in a private runtime secret or enter it interactively. Do not commit a real key, a signed download URL, a local token file, or raw error output. Rotate any key disclosed in messages. Regeneration can change voice color, pauses and length even with the same parameters.

```bash
read -rsp 'Gemini key: ' GEMINI_API_KEY
export GEMINI_API_KEY
python charon.py                        # available TTS models
python charon.py gemini-2.5-flash-preview-tts 0 21
python acting.py gemini-2.5-flash-preview-tts 7 21
unset GEMINI_API_KEY
python cues.py build/take0.wav
python cues.py build/read7.wav
```

The slice is zero-based with the end excluded. These scripts write to build/ to protect the accepted WAVs. Audition there. If replacing takes, update the two WAV inputs in a working copy, the take and end arrays in timing.py and the second-take ranges in master.py. Re-check duration, word boundaries and line count. The [voice cue sheet](docs/voice.csv) records which file, in point, out point, target onset and tempo each sentence uses. It distinguishes the first-take marks from the actual chosen performances.

The pause finder takes the maximum absolute sample in each 10 ms block. It reports quiet runs longer than 180 ms at a threshold of 330 on signed 16-bit samples. These are candidates. Breathing, a soft consonant or room noise may cross that threshold. Audition the transitions with headphones and a phone speaker. The mixer includes 104 ms of pre-roll and 79 ms of trailing audio, then fades the entrance and exit. This protects initial consonants while controlling boundary clicks.

### Dialogue processing

- Resample 24 kHz to 48 kHz with a polyphase filter. Doubling the playback rate without resampling would also raise pitch.
- For replacement lines calculate the usable slot as next anchor minus current onset minus 0.27 s. Use FFmpeg atempo when the take would overrun materially. Ratios within six percent of unity are left natural. The compiled cue sheet shows unity for the selected takes. Most of the gain in pace came from shortening spaces between decisions.
- Apply a second-order 75 Hz high-pass to reduce low rumble. Normalize against standard deviation toward 0.131 with gain capped at 12. Give zero-based line 10 an extra factor of 1.22. Lines 6, 12 and 19 use 0.91. Fade in over 1,800 samples and out over 2,600. Shape the assembled track with tanh at gain 1.18.
- In the first release, short delayed copies at 74, 129 and 237 ms implied a reflective room. The final narration uses its own dry processing so the timing and intimacy remain clear.

## 11. Score and mix

### First release

The Sound score brief called for fragile celesta over low strings, room around the voice and a brass-and-strings release. The planned sections were 0–10 s for the opening threat, 10–32 for the quiet meeting, 32–54 for tension, 54–72 for release and 72–81 for the final chill. score.wav contains the accepted performance. The [first mixer](mix.py) uses piecewise-linear automation to lower it near the order and bring it back for the revelation.

A separate effects reel requested a small bell, wing beats, archery movement, bouncing metal and a tearing impact. The actual cue file needs to be heard before assigning sections. In particular, the archery request produced a pitched sound. The mixer relies on a shaped noise sweep and impact instead. Effects use short ramps to avoid clicks. The score and speech were never baked together at generation time.

| Effect | Original cue time in seconds | Source treatment |
|---|---|---|
| Bell | 1.55, 26.05, 49.25, 78.90 | Slice 0.13–3.85 of fx.wav at 0.87 speed |
| Wing motion | 0, 34.22, 68.18, 76.86 | Slice 4.01–7.85 at 0.72 speed |
| Crown | 62.42 and 62.44 | Metal bounce with a second lower chime |
| Tear and impact | 31.04, 58.56, 76.54 | Different regions of the reel’s ending |
| Movement noise | 44, 57.37, 54, 68.28 | Seed 92, smoothed noise with a sine-squared envelope and small stereo offset |

bed.py moves the starts through nt(). It preserves the effect tails unless they reach the end of the film. A faster action may therefore retain a long decay. Listen for competing tails just before a spoken line.

### Final release

The creator supplied Golden-brown-slow.mp3, a slowed recording of Golden Brown by The Stranglers. We sampled multiple points across its roughly 259 seconds to locate the opening theme and a later instrumental passage. The aim was to minimize interference from sung words while keeping a recognizable musical pulse. No external music download is needed. The public repository omits the standalone track, isolated song bed and temporary listening samples. The final film contains the edited music. A social platform’s music catalog is not proof of rights for other distribution.

The edit parameters for an authorized local copy are in bed.py. The opening starts at track time 0.04 s and plays for 24 s. The later passage starts at track time 145.55 s and enters the film at 22.75 s for 44.25 s. Linear ramps overlap by 1.25 s. The opening fade is 0.4 s and the closing fade is 2.4 s. Each section is scaled to a standard deviation of 0.135 before automation. A different release, playback speed or amount of leading silence will move the musical entrance. Do not assume the timings transfer to another recording.

The remix expects sufficient length and stereo 48 kHz PCM after decoding. For an original replacement track, edit the two piece calls to suit its phrase lengths or build a continuous 67-second stereo bed. Keep the voice and effects separate. For a version without the supplied music, the first film and its score are available.

### Making space for words

1. Reduce speech-band competition by subtracting 36 percent of a second-order 400–4,200 Hz band-pass of the accompaniment. This is a broad tonal reduction and does not isolate vocals.
2. Compute narration RMS in 480-sample windows at 48 kHz. That gives one value per 10 ms. A centered maximum filter spans 27 windows so the music stays down across short breaks and begins dipping ahead of consonants.
3. Divide by 0.064 and clamp to 0–1. Smooth with a Gaussian of sigma nine windows. Repeat each value for 480 samples. The music multiplier is 0.57 − 0.33 × envelope. Fully active speech takes it to 0.24 before scene-specific gain, roughly 7.5 dB lower than an unoccupied passage.
4. Apply the additional curve in master.py. Its deepest reduction surrounds the order. Add the effects at 0.72, then process the total through tanh at gain 1.25 and multiply by 0.966.
5. The reported speech advantage of 13.40 dB measures 20 log10 of the ratio of speech and music standard deviations where the smoothed envelope exceeds 0.7. It excludes effects and the final nonlinear stage. It is not the integrated loudness of the film.
6. The first AAC tests exceeded 0 dB true peak. For the final export we upsampled to 192 kHz, limited to 0.77 with automatic makeup disabled and latency compensated, returned to 48 kHz, and reduced gain by 2.5 dB. Re-measuring the encoded AAC gave −15.8 LUFS integrated, 3.0 LU loudness range and −2.2 dBFS true peak. Measure after encoding because resampling and lossy coding can create higher peaks.

## 12. Verification and delivery

The archived MP4s in films/ are the delivered versions. Preserve them when experimenting. The final is 42,271,050 bytes with 2,010 H.264 pictures, 720 × 1280, 30 fps, BT.709, YUV 4:2:0, stereo AAC and a 67.000-second duration for both streams. The first release is 45,875,652 bytes. Both have SHA-256 entries in films/SHA256SUMS.

The raw stream from OpenCV is BGR24. FFmpeg receives width, height, rate and pixel format explicitly. It converts to BT.709 YUV, uses libx264 at CRF 16 with the veryfast preset and two threads, and writes an MP4. The final mux copies the video stream, uses 224 kb/s AAC for the remixed track and moves the index to the front for progressive playback.

```bash
sha256sum -c films/SHA256SUMS
python tools/verify.py
ffprobe -v error -show_streams -of json films/North-Tower-Charon.mp4
ffmpeg -hide_banner -i films/North-Tower-Charon.mp4 -vn -af ebur128=peak=true -f null -
ffmpeg -v error -i films/North-Tower-Charon.mp4 -map 0 -c copy -f streamhash -
ffmpeg -i build/North-Tower-Charon.mp4 -i films/North-Tower-Charon.mp4 -lavfi ssim -an -f null -
```

### What was actually verified

- The scanner was rerun on the private reference and returned 5,183 frames and 107 candidate segments.
- All 40 camera midpoints rendered into nonblank 720 × 1280 arrays. The atlas was extracted from the delivered movie and reviewed at phone scale.
- The repository remix was run using the completed source-frame cache and original supplied recording. It passed a full decode. The rebuilt charonMix.wav and the encoded AAC stream matched their production counterparts by SHA-256.
- The rebuilt encoded picture stream had a different hash. Comparing decoded frames across the entire film yielded mean SSIM 0.999878. This does not promise byte identity on other systems. The repository includes the exact originals so comparison is possible. The full cache was reused for this check, so it does not constitute a second clean render of every 3D frame.
- The original production files were verified after Drive upload by comparing their returned checksums to local files. A player preview can fail even if the bytes are valid. Check size, checksum and full decode before changing the resolution.

### Faults worth preserving in the record

| Symptom | Cause or evidence | Repair and regression test |
|---|---|---|
| Viewer sees the same story and footage | Initial work was an edit of the reference | Remove the reference from the build graph. Trace each final frame to frame(t). |
| Bell appears buried | Low camera intersected the courtyard | Move both the creature and camera up. Review shot 24 across the full swing. |
| Gold wall replaces the final reveal | Pullback went behind a nearby prop | Reduce travel. Inspect 78.7 on the source clock and 65.2 on the delivery clock. |
| Premature JPEG warnings | Encoder caught up with the render worker | Finish drawing first. The repository writes a temporary JPEG before atomic rename and checks the end marker on resume. A marker is not a full decode. |
| Updated camera does not appear | Cached image still exists | Move raw/ aside or invalidate the affected frame range, then render again. |
| Voice seems quiet despite large waveform peaks | Music competes around the consonants | Compare phone and headphone playback, reduce the music band and check the envelope. |
| Long TTS file contains little speech | A generation returned extensive silence | Inspect quiet runs, listen to the tail and request a shorter scene. |
| Captions drift after a voice change | Source-line durations were reused | Re-mark the chosen take and recalculate caption spans after tempo adjustment. |

## 13. How to make the next film

A practical handoff to another AI starts with the actual constraints. Record which assets are approved, what may change, the audience’s device, duration, narration language, voice, render budget, rights and intended delivery channel. Separate the request for a new story from permission to reuse any footage. Ask a focused question only when the answer changes the work.

### Suggested production order

1. Write a one-sentence premise, a promise, a visual clue and an irreversible decision. Describe what a viewer knows before and after each cut. If a story needs a paragraph to explain its magic, add one visible demonstration.
2. Make a shot table with source time, camera position, focus, vertical FOV, dominant silhouette, movement, line and sound cue. Keep one authoritative timebase for every column. Use docs/voice.csv and docs/shots.md as examples.
3. Build the prop and two actors first. Render the same prop from the first and second recognition angles. Reduce to 180 × 320. If the viewer cannot recognize it, change the silhouette before adding particles.
4. Record one complete narration and a second pass for the emotional turning point. Separate text from acting notes. Listen for fatigue, cadence, pronunciation, clipped ends, speaker drift and accidental spoken directions.
5. Assemble a low-cost animatic from shot midpoints and real narration. Check what a viewer sees during every important noun and verb. Avoid spending the entire render budget before solving timing.
6. Animate the root and contact points, then the torso, gaze, blink and secondary movement. Review each shot’s first, middle and last frame plus a short stretch across the cut. Use a neutral lighting pass to diagnose a silhouette problem.
7. Lock the scene clock, save the source frames and derive the delivery clock. Retiming and captions can then change without recomputing geometry. Keep intermediate files out of the versioned repository.
8. Listen to voice only, then score only, then add effects. Play the result quietly in mono. The viewer should understand the decision without reading captions. Watch the picture muted to see whether the prop still explains the decision.
9. Verify with a full decoder pass, compare durations, check color metadata, and listen through the AAC export. Make a fresh checksum manifest after final approval. Keep distinct filenames for revisions.
10. Publish only to the destination the creator authorized. Scan the staged tree for credentials and unrelated files. Record the commit ID and verify the remote branch. Deliver direct links to the completed video and source.

### Where the code is specific to this film

The project is a worked production, not a general screenplay parser. Changing lines.json alone cannot animate another story. If the length changes, update the camera boundaries and end conditions in film.py, the frame counts in draw.py, post.py and cut.py, the anchors in timing.py, the audio allocations in bed.py and master.py, the narration slices, all special word boundaries, the weather and flash windows, and the checks in tools/verify.py and tools/atlas.py. Revise docs/beats.txt before regenerating the atlas. For another resolution also update the framebuffer, projection, post masks, particle coordinates, caption canvas, FFmpeg dimensions and QA expectations.

To extend this into a series, first move timing and prop events into a validated scene manifest. Share a typed character pose between shots and explicitly store each character’s facing and prop owner at the cut. Improve eye targeting and ground contact before increasing polygon count. When cloth, close dialogue or complex contact animation become central, Blender with an armature, shape keys and IK is a reasonable replacement for the mesh generator. Keep the audio and delivery clocks independent of the renderer. A web composition tool such as Remotion is useful for reusable overlays if the series needs them. Adding a second compositor would currently duplicate post.py.

### Agent brief to reuse

> Create an original vertical fantasy short using the supplied reference for analysis of rhythm, staging and rendering. Preserve the approved constraints. Write down what the viewer believes at the start and what the final shot changes. Use one recurring object as visual evidence. Provide a readable shot timeline, independent voice and effects tracks, reproducible camera code, a small contact sheet, and the finished MP4. Identify every borrowed asset and keep credentials outside the repository. Verify the actual delivery file, report any untested assumptions, and link the exact version reviewed.

### Further reading

- [ModernGL standalone contexts](https://moderngl.readthedocs.io/en/latest/reference/moderngl.html) and [Pyrr matrices](https://pyrr.readthedocs.io/en/latest/api_matrix.html)
- [OpenCV image processing](https://docs.opencv.org/4.x/d7/dbd/group__imgproc.html) and [Pillow text drawing](https://pillow.readthedocs.io/en/stable/reference/ImageDraw.html)
- [Gemini speech generation](https://ai.google.dev/gemini-api/docs/speech-generation)
- [SciPy polyphase resampling](https://docs.scipy.org/doc/scipy/reference/generated/scipy.signal.resample_poly.html) and [SOS filtering](https://docs.scipy.org/doc/scipy/reference/generated/scipy.signal.sosfilt.html)
- [FFmpeg filters](https://ffmpeg.org/ffmpeg-filters.html), [ffprobe](https://ffmpeg.org/ffprobe.html) and [GitHub large-file guidance](https://docs.github.com/en/repositories/working-with-files/managing-large-files/about-large-files-on-github)
