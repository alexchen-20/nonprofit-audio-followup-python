"""Small domain workflow for a nonprofit audio note."""

from __future__ import annotations

import json
import os
import time
from dataclasses import dataclass
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from openai import OpenAI


INFRAI_BASE_URL = "https://api.infrai.cc/v1"


@dataclass(frozen=True)
class AudioNote:
    """The audio object and the transcript produced for the note."""

    audio_key: str
    transcript: str


@dataclass(frozen=True)
class ActionPlan:
    receipt: bool
    volunteer_reminder: bool
    campaign_report: bool


def decide_actions(transcript: str) -> ActionPlan:
    """Turn a transcript into deterministic nonprofit follow-up work."""

    text = transcript.casefold()
    return ActionPlan(
        receipt="donation" in text or "receipt" in text,
        volunteer_reminder="volunteer" in text or "shift" in text,
        campaign_report="campaign" in text or "report" in text,
    )


class InfraiRequestError(RuntimeError):
    """A business response returned by an Infrai REST request."""


def _envelope(response: Any) -> dict[str, Any]:
    """Decode the application envelope before interpreting HTTP status."""

    payload = json.loads(response.read().decode("utf-8"))
    if not payload.get("ok"):
        raise InfraiRequestError(str(payload.get("error", "request rejected")))
    return payload


def presign_audio(bucket: str, key: str) -> str:
    """Request a PUT URL for the audio; both calls use INFRAI_API_KEY."""

    api_key = os.environ["INFRAI_API_KEY"]
    request = Request(
        f"{INFRAI_BASE_URL}/storage/object/presign/{bucket}/{key}",
        data=json.dumps({
            "op": "put",
            "expires_seconds": 900,
            "content_type": "audio/mpeg",
            "idempotency_key": f"audio:{bucket}:{key}",
        }).encode("utf-8"),
        headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
        method="POST",
    )
    for attempt in range(3):
        try:
            with urlopen(request, timeout=20) as response:
                return str(_envelope(response)["data"]["url"])
        except HTTPError as error:
            if error.code != 429 or attempt == 2:
                if error.code >= 400 and error.code < 500:
                    raise InfraiRequestError(str(_envelope(error))) from error
                raise
            delay = error.headers.get("Retry-After")
            time.sleep(float(delay) if delay else 2**attempt)
        except URLError:
            raise
    raise InfraiRequestError("presign request did not complete")


def classify_transcript(transcript: str) -> str:
    """Ask the OpenAI-compatible endpoint for a concise staff-facing summary."""

    client = OpenAI(base_url="https://api.infrai.cc/v1", api_key=os.environ["INFRAI_API_KEY"])
    response = client.chat.completions.create(
        model="auto",
        messages=[
            {"role": "system", "content": "Summarize nonprofit follow-up in one sentence."},
            {"role": "user", "content": transcript},
        ],
    )
    return response.choices[0].message.content or ""


def process_note(note: AudioNote) -> dict[str, Any]:
    """Produce the observable receipt, reminder, and reporting decision."""

    actions = decide_actions(note.transcript)
    return {"audio_key": note.audio_key, "actions": actions.__dict__}

