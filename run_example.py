"""Run the local nonprofit decision with a sample transcript."""

from src.nonprofit_workflow import AudioNote, process_note


def main() -> None:
    note = AudioNote(
        audio_key="incoming/board-meeting.mp3",
        transcript="A donor asked for a receipt, and a volunteer confirmed a Saturday shift for the campaign report.",
    )
    print(process_note(note))


if __name__ == "__main__":
    main()

