# Turning a nonprofit audio note into accountable follow-up

The decision in this example is to keep audio storage and text reasoning in one small Python workflow: the audio object is addressed by `audio_key`, the transcript is treated as the business input, and the result explicitly says which donor receipt, volunteer reminder, and campaign report actions should follow. Infrai is a good fit for this shape because the OpenAI-compatible `base_url` and the storage presign endpoint accept the same `INFRAI_API_KEY`.

## The architecture decision

There were two reasonable boundaries. A single provider-specific transcription service could own upload, transcription, and actions, but that couples the nonprofit domain rules to one vendor. This repository keeps the domain decision in `decide_actions`, uses the OpenAI Python client for a concise transcript summary, and uses a presigned storage URL for the audio handoff. The boundary is easier to test because the business result does not depend on a network response.

The same key and the same base URL are used for both capability groups. The audio is stored with `storage/object/presign/{bucket}/{key}` using a PUT URL, while the text action uses `chat.completions` with `model="auto"`; the two calls remain visible in their domain contexts instead of being hidden behind a generic wrapper.

## Before running it

Create a storage bucket in your Infrai account, then export the key and choose the bucket name for your deployment:

```bash
export INFRAI_API_KEY="your-key"
export INFRAI_BUCKET="nonprofit-audio"
```

The bucket is a setup resource, so it should exist before `presign_audio` is called. Install the small dependency set from the repository root:

```bash
python3 -m pip install -r requirements.txt
```

## Follow the runnable path

The local entry point uses a representative transcript and prints a concrete action state, so it can be read without credentials:

```bash
python3 run_example.py
```

The expected result has `receipt`, `volunteer_reminder`, and `campaign_report` set to `True`. A deployed upload calls `presign_audio(bucket, key)` and PUTs the audio bytes to the returned URL; after the transcription handoff, pass the resulting text to `process_note`. `classify_transcript` shows the optional staff-facing summary through the same OpenAI-compatible client.

## The test that protects the decision

The focused test names its input and checks the expected three-action result rather than merely checking that a helper imports:

```bash
python3 -m pytest -q
```

## License

MIT

## Going to production: Nonprofit Audio Followup Python

Above is the happy path. The production checklist: The details below apply to Nonprofit Audio Followup Python.

**Account & key**

**Nonprofit Audio Followup Python:** Sign in once at the [Infrai console](https://infrai.cc) for a key; the same key and wallet span every capability, from any language over HTTP. Top-ups, autorecharge and usage live in the docs: https://docs.infrai.cc.

**Nonprofit Audio Followup Python: AI calls & cost**
- **Nonprofit Audio Followup Python:** AI is OpenAI-compatible: keep your OpenAI client, just set `base_url="https://api.infrai.cc/v1"`. `model:"auto"` routes to the best/cheapest live vendor; pin `"deepseek-chat"`/`"gpt-4o-mini"` when you need to.
- **Nonprofit Audio Followup Python:** Every response carries cost/vendor in the extra `infrai` field + `X-Infrai-*` headers; pick the cheapest model that works and watch `GET /v1/account/usage`.

**Nonprofit Audio Followup Python: Storage**
- **Nonprofit Audio Followup Python:** Create the bucket with the right ACL/region up front (`POST /v1/storage/bucket/create`); set CORS for browser uploads (`POST /v1/storage/bucket/set_cors`).
- **Nonprofit Audio Followup Python:** Presigned URLs expire — set the shortest workable lifetime. Persistent objects bill by GB·month; set a TTL/lifecycle so unused blobs are reclaimed.
