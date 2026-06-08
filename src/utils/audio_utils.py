import os
from pydub import AudioSegment

def validate_audio_file(file_path: str) -> bool:
    valid_extensions = ['.mp3', '.wav', '.ogg', '.flac', '.m4a']
    _, ext = os.path.splitext(file_path)
    return ext.lower() in valid_extensions

def get_audio_duration(file_path: str) -> float:
    try:
        audio = AudioSegment.from_file(file_path)
        return len(audio) / 1000
    except Exception:
        return 0.0

def convert_to_wav(input_path: str, output_path: str) -> bool:
    try:
        audio = AudioSegment.from_file(input_path)
        audio.export(output_path, format="wav")
        return True
    except Exception:
        return False

def split_audio(input_path: str, chunk_duration_ms: int = 60000) -> list:
    audio = AudioSegment.from_file(input_path)
    chunks = []
    for i, start in enumerate(range(0, len(audio), chunk_duration_ms)):
        chunk = audio[start:start + chunk_duration_ms]
        chunks.append({
            "index": i,
            "start_time": start / 1000,
            "end_time": min(start + chunk_duration_ms, len(audio)) / 1000,
            "audio_segment": chunk
        })
    return chunks
