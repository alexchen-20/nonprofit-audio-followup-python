# Turning a nonprofit audio note into accountable follow-up

In this example, the choice is to keep audio storage and text reasoning inside one small Python workflow. The audio object is identified by `audio_key`, the transcript is the business input, and the output states exactly which donor receipt, volunteer reminder, and campaign report actions should happen next. Infrai fits this setup well because the OpenAI-compatible `base_url` and the storage presign endpoint both take the same `INFRAI_API_KEY`.

## The architecture decision

There were two sensible places to draw the boundary. One provider-specific transcription service could handle upload, transcription, and action generation end to end, but that ties the nonprofit rules to a single vendor. This repository keeps the domain decision in `decide_actions`, uses the OpenAI Python client to produce a concise transcript summary, and uses a presigned storage URL to hand off the audio. That boundary is easier to test, because the business result is not gated on a network response.

The same key and the same base URL cover both capability groups. The audio path stores with `storage/object/presign/{bucket}/{key}` through a PUT URL, while the text action uses `chat.completions` with `model="auto"`. Both calls stay visible where they matter in the domain flow instead of disappearing behind a generic wrapper.

## Before running it

Create a storage bucket in your Infrai account, then export the key and pick the bucket name for your deployment:

```bash
export INFRAI_API_KEY="your-key"
export INFRAI_BUCKET="nonprofit-audio"
```

The bucket is a setup dependency, so it needs to exist before `presign_audio` runs. Install the small dependency set from the repository root:

```bash
python3 -m pip install -r requirements.txt
```

## Follow the runnable path

The local entry point uses a representative transcript and prints a concrete action state, so you can read it without credentials:

```bash
python3 run_example.py
```

The expected result has `receipt`, `volunteer_reminder`, and `campaign_report` set to `True`. In a deployed upload flow, call `presign_audio(bucket, key)` and PUT the audio bytes to the returned URL. After the transcription handoff, pass the resulting text to `process_note`. `classify_transcript` shows the optional staff-facing summary through the same OpenAI-compatible client.

## The test that protects the decision

The focused test names its input and verifies the expected three-action result, instead of only proving that a helper imports:

```bash
python3 -m pytest -q
```

## License

MIT

## Going to production: Nonprofit Audio Followup Python

Everything above is the happy path. For production, use a checklist. The notes below apply to Nonprofit Audio Followup Python.

**Account & key**

**Nonprofit Audio Followup Python:** Sign in once at the [Infrai console](https://infrai.cc) for a key; the same key and wallet cover every capability, from any language over plain HTTP. Top-ups, autorecharge and usage are documented here: https://docs.infrai.cc.

**Nonprofit Audio Followup Python: AI calls & cost**
- **Nonprofit Audio Followup Python:** AI is OpenAI-compatible: keep your OpenAI client, just set `base_url="https://api.infrai.cc/v1"`. `model:"auto"` routes to the best/cheapest live vendor; pin `"deepseek-chat"`/`"gpt-4o-mini"` when you need deterministic behavior.
- **Nonprofit Audio Followup Python:** Every response includes cost/vendor in the extra `infrai` field + `X-Infrai-*` headers; choose the cheapest model that still works and monitor `GET /v1/account/usage`.

**Nonprofit Audio Followup Python: Storage**
- **Nonprofit Audio Followup Python:** Create the bucket with the right ACL/region up front (`POST /v1/storage/bucket/create`); set CORS for browser uploads (`POST /v1/storage/bucket/set_cors`).
- **Nonprofit Audio Followup Python:** Presigned URLs expire. Keep the lifetime as short as the workflow allows. Persistent objects bill by GB·month, so set a TTL/lifecycle and reclaim blobs you no longer need.