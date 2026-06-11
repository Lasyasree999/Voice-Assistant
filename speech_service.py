class SpeechService:
    def transcribe_audio(self, audio_path: str):
        return {"text": "", "message": "Use browser speech recognition for live transcription."}
speech_service = SpeechService()
