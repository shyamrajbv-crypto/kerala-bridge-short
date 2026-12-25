import asyncio
import json
import math
import re
import subprocess
import sys
from pathlib import Path

import edge_tts

STORY = Path(__file__).resolve().parent
SCRIPT = STORY / "script.txt"
VOICE_MP3 = STORY / "voice.mp3"
WORDS_JSON = STORY / "words.json"


def _norm(s: str) -> str:
    return re.sub(r"[^a-z0-9']+", "", s.lower())


def _split_compound_word(item: dict) -> list[dict]:
    """Split Edge TTS merged tokens like 'in 1831' proportionally by character count."""
    parts = item["w"].split()
    if len(parts) <= 1:
        return [item]
    s, e = float(item["s"]), float(item["e"])
    total_chars = sum(len(p) for p in parts)
    out = []
    cur = s
    for i, p in enumerate(parts):
        if i == len(parts) - 1:
            nxt = e
        else:
            nxt = cur + (e - s) * (len(p) / total_chars)
        out.append({"w": p, "s": round(cur, 3), "e": round(nxt, 3)})
        cur = nxt
    return out


async def synthesize(voice: str, rate: str, pitch: str, out_mp3: Path, out_json: Path):
    raw_text = SCRIPT.read_text(encoding="utf-8").strip()
    tts_text = " ".join(" ".join(raw_text.splitlines()).split())

    communicate = edge_tts.Communicate(
        tts_text,
        voice=voice,
        rate=rate,
        pitch=pitch,
        boundary="WordBoundary",
    )

    audio_chunks = []
    raw_words = []
    async for chunk in communicate.stream():
        if chunk["type"] == "audio":
            audio_chunks.append(chunk["data"])
        elif chunk["type"] == "WordBoundary":
            s = chunk["offset"] / 10_000_000.0
            d = chunk["duration"] / 10_000_000.0
            item = {"w": chunk["text"].strip(), "s": round(s, 3), "e": round(s + d, 3)}
            raw_words.extend(_split_compound_word(item))

    if not audio_chunks or not raw_words:
        raise RuntimeError(f"Incomplete synthesis for {voice}")

    out_mp3.write_bytes(b"".join(audio_chunks))

    # Align display punctuation from script.txt when tokens match
    script_tokens = [t for t in raw_text.split() if _norm(t)]

    words = []
    last = 0.0
    overlaps = 0
    for item in raw_words:
        w = item["w"]
        if not w:
            continue
        s, e = float(item["s"]), float(item["e"])
        if s < last:
            overlaps += 1
            s = last
        if e < s:
            e = s
        if not (math.isfinite(s) and math.isfinite(e) and last <= s <= e):
            raise ValueError(f"Invalid word timing: {item} (last={last})")
        words.append({"w": w, "s": round(s, 3), "e": round(e, 3)})
        last = words[-1]["e"]

    if len(words) == len(script_tokens) and all(
        _norm(a["w"]) == _norm(b) for a, b in zip(words, script_tokens)
    ):
        for a, b in zip(words, script_tokens):
            a["w"] = b
        punct_aligned = True
    else:
        punct_aligned = False

    out_json.write_text(json.dumps(words, ensure_ascii=False, indent=2), encoding="utf-8")

    dur = float(
        subprocess.check_output(
            [
                "ffprobe",
                "-v",
                "error",
                "-show_entries",
                "format=duration",
                "-of",
                "default=noprint_wrappers=1:nokey=1",
                str(out_mp3),
            ],
            text=True,
        ).strip()
    )
    speech = sum(x["e"] - x["s"] for x in words)
    gap = sum(words[i + 1]["s"] - words[i]["e"] for i in range(len(words) - 1))
    print(f"Voice: {voice} (rate={rate}, pitch={pitch})")
    print(f"Duration: {dur:.3f}s | Speech: {speech:.2f}s | Gaps: {gap:.2f}s | Words: {len(words)} | Overlaps clamped: {overlaps} | Punctuation aligned: {punct_aligned}")
    if not punct_aligned:
        print(f"  Script tokens: {len(script_tokens)} vs words: {len(words)}")

    keys = {"kunju", "ducks", "see", "temple", "laughs", "rajan", "lockstep", "left", "shriek", "louder", "crack", "snaps", "emerald", "wait", "swing", "resonance", "broughton", "1831", "break", "sunrise", "muddy"}
    print("Key word cues:")
    for idx, x in enumerate(words):
        if _norm(x["w"]) in keys:
            print(f"  [{idx:3d}] {x['w']:<14} {x['s']:6.3f}s -> {x['e']:6.3f}s")


if __name__ == "__main__":
    voice = sys.argv[1] if len(sys.argv) > 1 else "en-US-AndrewMultilingualNeural"
    rate = sys.argv[2] if len(sys.argv) > 2 else "+12%"
    pitch = sys.argv[3] if len(sys.argv) > 3 else "+0Hz"
    out_mp3 = Path(sys.argv[4]) if len(sys.argv) > 4 else VOICE_MP3
    out_json = Path(sys.argv[5]) if len(sys.argv) > 5 else WORDS_JSON
    asyncio.run(synthesize(voice, rate, pitch, out_mp3, out_json))
