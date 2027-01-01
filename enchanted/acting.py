import json, urllib.request as u, urllib.error as e, pathlib, base64, wave, sys
import os

key = os.environ.get("GEMINI_API_KEY")
if not key:
    sys.exit("Set GEMINI_API_KEY in your private shell or secret manager.")


def api(path, data=None):
    try:
        req = u.Request(
            "https://generativelanguage.googleapis.com/v1beta/" + path,
            data=json.dumps(data).encode() if data else None,
            headers={"x-goog-api-key": key, "Content-Type": "application/json"},
        )
        return json.load(u.urlopen(req, timeout=110))
    except e.HTTPError as ex:
        print("Gemini request failed", ex.code)
        sys.exit(1)


if len(sys.argv) == 1:
    print(
        [m["name"] for m in api("models?pageSize=500")["models"] if "tts" in m["name"]]
    )
    quit()
lines = json.load(open("lines.json"))
a, b = map(int, sys.argv[2:4])
script = " ".join(l["text"] for l in lines[a:b])
r = api(
    "models/" + sys.argv[1] + ":generateContent",
    {
        "contents": [
            {
                "parts": [
                    {
                        "text": "Read this scene as a young British knight in a close intimate cinematic drama. Speak naturally, like talking to a trusted friend. Let your breath catch in fear. Shout the order Shoot! Then soften to a stunned whisper at the bell. End with real awe and a shaky smile.\n\n"
                        + script
                    }
                ]
            }
        ],
        "generationConfig": {
            "responseModalities": ["AUDIO"],
            "speechConfig": {
                "voiceConfig": {"prebuiltVoiceConfig": {"voiceName": "Charon"}}
            },
        },
    },
)
if not r.get("candidates") or not r["candidates"][0].get("content"):
    sys.exit("No audio returned. Inspect provider settings.")
pathlib.Path("build").mkdir(exist_ok=True)
raw = base64.b64decode(r["candidates"][0]["content"]["parts"][0]["inlineData"]["data"])
with wave.open("build/read%d.wav" % a, "wb") as f:
    f.setparams((1, 2, 24000, 0, "NONE", "NONE"))
    f.writeframes(raw)
print(len(raw) / 48000)
