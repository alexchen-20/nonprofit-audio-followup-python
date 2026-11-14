from src.nonprofit_workflow import AudioNote, decide_actions, process_note


def test_transcript_selects_all_three_nonprofit_actions() -> None:
    transcript = "The donor needs a receipt; the volunteer confirmed a shift; add this to the campaign report."

    assert decide_actions(transcript).receipt is True
    assert process_note(AudioNote("notes/meeting.mp3", transcript))["actions"] == {
        "receipt": True,
        "volunteer_reminder": True,
        "campaign_report": True,
    }

