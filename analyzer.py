import numpy as np
from moviepy.editor import VideoFileClip

def analyze_video(video_path, threshold_factor=1.5, min_duration=3):
    """
    Analyzes the video to find highlights based on audio loudness.
    Returns a list of (start, end) timestamps.
    """
    print(f"Analyzing {video_path} for audio highlights...")
    
    try:
        clip = VideoFileClip(video_path)
        # Extract audio
        audio = clip.audio
        
        # We'll break audio into chunks to analyze volume
        chunk_duration = 1.0 # seconds
        duration = clip.duration
        
        volumes = []
        timestamps = []
        
        for t in np.arange(0, duration, chunk_duration):
            # Get audio chunk
            chunk = audio.subclip(t, min(t + chunk_duration, duration))
            # Calculate RMS (Root Mean Square) amplitude
            # audio.to_soundarray() returns numpy array of samples
            # We take max volume in this chunk or average
            chunk_data = chunk.to_soundarray(fps=22050)
            if chunk_data is None:
                continue
                
            # RMS
            rms = np.sqrt(np.mean(chunk_data**2))
            volumes.append(rms)
            timestamps.append(t)
            
        if not volumes:
            return []
            
        # Calculate threshold
        avg_volume = np.mean(volumes)
        threshold = avg_volume * threshold_factor
        
        highlights = []
        current_start = None
        
        for i, vol in enumerate(volumes):
            t = timestamps[i]
            if vol > threshold:
                if current_start is None:
                    current_start = t
            else:
                if current_start is not None:
                    # End of highlight
                    if t - current_start >= min_duration:
                        highlights.append((current_start, t))
                    current_start = None
                    
        # Check if last segment was a highlight
        if current_start is not None and duration - current_start >= min_duration:
             highlights.append((current_start, duration))
             
        print(f"Found {len(highlights)} highlights.")
        return highlights
        
    except Exception as e:
        print(f"Error analyzing video: {e}")
        return []

def rank_highlights(video_path, highlights):
    """
    Ranks highlights based on multiple factors:
    - Audio intensity (peak volume)
    - Duration (prefer 3-8 second clips)
    - Audio variance (sudden changes = excitement)
    
    Returns list of (score, video_path, start, end) tuples sorted by score (descending)
    """
    if not highlights:
        return []
    
    print(f"Ranking {len(highlights)} highlights from {video_path}...")
    
    try:
        clip = VideoFileClip(video_path)
        audio = clip.audio
        
        ranked = []
        
        for start, end in highlights:
            duration = end - start
            
            # Extract audio for this segment
            segment_audio = audio.subclip(start, end)
            audio_data = segment_audio.to_soundarray(fps=22050)
            
            # Calculate metrics
            peak_volume = np.max(np.abs(audio_data))
            avg_volume = np.sqrt(np.mean(audio_data**2))
            variance = np.var(audio_data)
            
            # Scoring (weighted combination)
            # 1. Peak volume score (0-1)
            volume_score = min(peak_volume * 3, 1.0)  # Normalize
            
            # 2. Duration score (prefer 3-8 seconds)
            if 3 <= duration <= 8:
                duration_score = 1.0
            elif duration < 3:
                duration_score = duration / 3.0
            else:
                duration_score = max(0.5, 1.0 - (duration - 8) / 10.0)
            
            # 3. Variance score (more dynamic = better)
            variance_score = min(variance * 1000, 1.0)  # Normalize
            
            # Combined score (weighted average)
            score = (volume_score * 0.5 + duration_score * 0.2 + variance_score * 0.3)
            
            ranked.append((score, video_path, start, end, duration))
        
        # Sort by score (descending)
        ranked.sort(reverse=True, key=lambda x: x[0])
        
        return ranked
        
    except Exception as e:
        print(f"Error ranking highlights: {e}")
        return []

def select_best_highlights(all_ranked_highlights, target_duration=60.0, max_from_same_video=2):
    """
    Selects the best highlights to create a compilation of approximately target_duration seconds.
    Ensures diversity by limiting clips from the same video.
    
    Args:
        all_ranked_highlights: List of (score, video_path, start, end, duration) tuples
        target_duration: Target total duration in seconds (default: 60)
        max_from_same_video: Maximum clips to take from the same video (default: 2)
    
    Returns:
        List of (video_path, start, end) tuples for the final compilation
    """
    if not all_ranked_highlights:
        return []
    
    print(f"Selecting highlights for ~{target_duration}s compilation...")
    
    selected = []
    total_duration = 0.0
    video_counts = {}  # Track how many clips from each video
    
    for score, video_path, start, end, duration in all_ranked_highlights:
        # Check if we've reached target duration
        if total_duration >= target_duration:
            break
        
        # Check diversity constraint
        count = video_counts.get(video_path, 0)
        if count >= max_from_same_video:
            continue  # Skip if too many from this video
        
        # Check if adding this clip would exceed target by too much
        if total_duration + duration > target_duration + 5:  # Allow 5s buffer
            continue
        
        # Add this highlight
        selected.append((video_path, start, end))
        total_duration += duration
        video_counts[video_path] = count + 1
        
        print(f"  Selected: {video_path} [{start:.1f}s - {end:.1f}s] (score: {score:.3f}, duration: {duration:.1f}s)")
    
    print(f"Total compilation duration: {total_duration:.1f}s with {len(selected)} clips")
    
    return selected
