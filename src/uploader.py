import json
import os
from pathlib import Path

from google import genai

STATE_FILE = Path("data/state.json")

def load_state() -> dict:
    if STATE_FILE.exists():
        return json.loads(STATE_FILE.read_text(encoding="utf-8"))
    return {}

def save_state(state: dict) -> None:
    STATE_FILE.parent.mkdir(parents=True, exist_ok=True)
    STATE_FILE.write_text(json.dumps(state, indent=2), encoding="utf-8")

def sync_to_gemini(articles: list[dict]) -> dict:
    client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
    state = load_state()

    counts = {"added": 0, "updated": 0, "skipped": 0}
    total_chunks_estimate = 0

    for art in articles:
        art_id = art["id"]
        prev = state.get(art_id)

        if prev and prev["hash"] == art["hash"]:
            counts["skipped"] += 1
            continue

        if prev and prev.get("file_name"):
            try:
                client.files.delete(name=prev["file_name"])
            except Exception as e:
                print(f"[WARN] Không xóa được file cũ {prev['file_name']}: {e}")

        uploaded_file = client.files.upload(file=art["path"])

        content_len = Path(art["path"]).stat().st_size
        chunks = max(1, (content_len + 3199) // 3200)
        total_chunks_estimate += chunks

        state[art_id] = {
            "hash": art["hash"],
            "updated_at": art["updated_at"],
            "file_name": uploaded_file.name,  # dạng: files/xxxxxxxx
            "file_uri": uploaded_file.uri,
            "path": art["path"],
        }
        if prev:
            counts["updated"] += 1
            print(f"[UPDATED] {art['title']} ({uploaded_file.name}, ~{chunks} chunks)")
        else:
            counts["added"] += 1
            print(f"[ADDED]   {art['title']} ({uploaded_file.name}, ~{chunks} chunks)")

    save_state(state)
    print(f"Estimated chunks embedded this run: {total_chunks_estimate}")
    return counts