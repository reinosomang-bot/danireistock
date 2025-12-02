import whisper
import os

def generate_subtitles(audio_path, model_size="base"):
    """
    Generates subtitles using OpenAI Whisper.
    Returns a list of subtitle segments with timestamps and text.
    """
    print(f"Generating subtitles for {audio_path} using model {model_size}...")
    
    try:
        model = whisper.load_model(model_size)
        result = model.transcribe(audio_path)
        
        segments = []
        for segment in result["segments"]:
            segments.append({
                "start": segment["start"],
                "end": segment["end"],
                "text": segment["text"].strip()
            })
            
        return segments
    except Exception as e:
        print(f"Error generating subtitles: {e}")
        return []
