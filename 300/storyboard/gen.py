# Генерирует эскизы кадров через Imagen 4 (тот же подход, что в Chaadaev/scripts/gen.py).
import base64, sys, requests
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from frames import F

env = {}
for l in open('/home/sevr/projects/Reklama/.env'):
    if '=' in l and not l.startswith('#'):
        k, v = l.strip().split('=', 1); env[k] = v.strip().strip('"\'')
KEY = env['GEMINI_API_KEY']
STYLE = (" Cinematic film storyboard frame, soft pencil sketch with light watercolor wash, "
         "cold pale blue for daylight scenes and warm amber gold for evening scenes, "
         "clean professional storyboard style, 16:9, no text, no letters, no logos, no watermark.")
OUT = Path(__file__).parent / "sketch"; OUT.mkdir(exist_ok=True)

only = {int(x) for x in sys.argv[1:]}
for f in F:
    if f.get("pack") or (only and f["n"] not in only):
        continue
    out = OUT / f"{f['n']:02d}.png"
    r = requests.post("https://generativelanguage.googleapis.com/v1beta/models/imagen-4.0-generate-001:predict",
        headers={"x-goog-api-key": KEY, "Content-Type": "application/json"},
        json={"instances": [{"prompt": f["p"] + STYLE}], "parameters": {"sampleCount": 1, "aspectRatio": "16:9"}},
        timeout=120)
    if r.status_code != 200:
        print(f["n"], "ERR", r.status_code, r.text[:300]); continue
    p = r.json().get("predictions")
    if not p:
        print(f["n"], "EMPTY", r.text[:300]); continue
    out.write_bytes(base64.b64decode(p[0]["bytesBase64Encoded"]))
    print(f["n"], "ok")
