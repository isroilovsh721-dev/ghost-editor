"""Ovozli xabarni o'zbekcha matnga aylantirish.

ELEVENLABS_API_KEY bo'lsa ElevenLabs Scribe ishlaydi. Bo'lmasa, serverning o'zida bepul Whisper modeli
(requirements-mahalliy.txt, birinchi marta ~1.6 GB yuklab oladi).
"""
import os
import subprocess

import requests

LOCAL_MODEL = "hostmepanda/whisper-large-v3-turbo-uzbek-ct2"
_local = None


class SttError(RuntimeError):
    pass


def transcribe(audio, names=()):
    text = _elevenlabs(audio, names) if os.environ.get("ELEVENLABS_API_KEY") else _whisper(audio)
    return text.strip()


def _elevenlabs(audio, names):
    # language_code shart: tilni o'zi aniqlasa, o'zbekchani turkcha deb o'ylaydi (sinovda shunday bo'ldi)
    data = {"model_id": os.environ.get("ELEVENLABS_STT_MODEL") or "scribe_v2", "language_code": "uzb", "tag_audio_events": "false"}
    if names:
        data["keyterms"] = [n for n in names if len(n) <= 50 and len(n.split()) <= 5][:100]
    try:
        r = requests.post("https://api.elevenlabs.io/v1/speech-to-text", data=data, files={"file": ("ovoz.ogg", audio, "audio/ogg")},
                          headers={"xi-api-key": os.environ["ELEVENLABS_API_KEY"]}, timeout=120)
    except requests.RequestException as e:
        raise SttError(f"ElevenLabs: {type(e).__name__}") from e
    if r.status_code != 200:
        raise SttError(f"ElevenLabs {r.status_code}: {r.text[:300]}")
    return r.json()["text"]


def _whisper(audio):
    global _local
    import numpy as np
    if _local is None:
        from faster_whisper import WhisperModel
        _local = WhisperModel(LOCAL_MODEL, device="cpu", compute_type="int8")
    p = subprocess.run(["ffmpeg", "-v", "error", "-i", "pipe:0", "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], input=audio, capture_output=True)
    if p.returncode:
        raise SttError(f"ffmpeg: {p.stderr.decode(errors='replace')[:300]}")
    segments, _ = _local.transcribe(np.frombuffer(p.stdout, np.float32), language="uz", beam_size=5)
    return " ".join(s.text.strip() for s in segments)
