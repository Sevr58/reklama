# Эскизы через OpenAI gpt-image-2 (ключ Gemini с 2026-11-24 отдаёт 403).
import base64, sys, requests
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from frames import F
STYLE = (" Cinematic film storyboard frame, soft pencil sketch with light watercolor wash, "
         "cold pale blue for daylight scenes and warm amber gold for evening scenes, "
         "clean professional storyboard style, no text, no letters, no logos, no watermark.")
OUT = Path(__file__).parent / "sketch"; OUT.mkdir(exist_ok=True)
env = {}
for l in open('/home/sevr/projects/Reklama/.env'):
    if '=' in l and not l.startswith('#'):
        k, v = l.strip().split('=', 1); env[k] = v.strip().strip('"\'')
only = {int(x) for x in sys.argv[1:]}
for f in F:
    if f.get("pack") or (only and f["n"] not in only):
        continue
    r = requests.post("https://api.openai.com/v1/images/generations",
        headers={"Authorization": "Bearer " + env["OPENAI_API_KEY"]},
        json={"model": "gpt-image-2", "prompt": f["p"] + STYLE, "size": "1536x1024", "quality": "medium", "n": 1},
        timeout=300)
    if r.status_code != 200:
        print(f["n"], "ERR", r.status_code, r.text[:300], flush=True); continue
    (OUT / f"{f['n']:02d}.png").write_bytes(base64.b64decode(r.json()["data"][0]["b64_json"]))
    print(f["n"], "ok", flush=True)
