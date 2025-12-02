from moviepy.editor import VideoFileClip, TextClip, CompositeVideoClip, concatenate_videoclips
import os

def create_short(video_path, start_time, end_time, crop_params, subtitles, output_file="output.mp4"):
    """
    Assembles the final video: cuts, crops, adds subtitles.
    """
    print(f"Creating short from {start_time} to {end_time}...")
    
    try:
        # Load video
        clip = VideoFileClip(video_path).subclip(start_time, end_time)
        
        # Crop
        cropped_clip = clip.crop(
            x1=crop_params['x1'], 
            y1=crop_params['y1'], 
            width=crop_params['width'], 
            height=crop_params['height']
        )
        
        # Resize to 1080x1920 (optional, but good for Shorts)
        # cropped_clip = cropped_clip.resize(height=1920)
        
        # Add subtitles
        subtitle_clips = []
        for sub in subtitles:
            # Adjust timestamps relative to clip start
            start = sub['start'] - start_time
            end = sub['end'] - start_time
            
            if start < 0: start = 0
            if end > clip.duration: end = clip.duration
            if start >= end: continue
            
            # Create text clip
            # Note: TextClip requires ImageMagick installed and configured
            txt_clip = TextClip(
                sub['text'], 
                fontsize=70, 
                color='yellow', 
                stroke_color='black', 
                stroke_width=2, 
                font='Arial-Bold', 
                method='caption',
                size=(cropped_clip.w * 0.8, None)
            )
            txt_clip = txt_clip.set_position(('center', 'bottom')).set_start(start).set_duration(end - start)
            subtitle_clips.append(txt_clip)
            
        final_video = CompositeVideoClip([cropped_clip] + subtitle_clips)
        
        # Write output
        final_video.write_videofile(output_file, codec='libx264', audio_codec='aac')
        print(f"Short created: {output_file}")
        return output_file
        
    except Exception as e:
        print(f"Error creating short: {e}")
        return None

def create_compilation_short(highlights_data, output_file="compilation_short.mp4"):
    """
    Creates a compilation short from multiple video clips.
    
    Args:
        highlights_data: List of tuples (video_path, start_time, end_time, crop_params, subtitles)
        output_file: Output filename
    
    Returns:
        Path to output file or None if error
    """
    print(f"\n{'='*60}")
    print(f"Creating compilation short with {len(highlights_data)} clips...")
    print(f"{'='*60}\n")
    
    try:
        from cropper import get_crop_coordinates
        
        processed_clips = []
        all_subtitles = []
        cumulative_time = 0.0
        
        for i, (video_path, start_time, end_time) in enumerate(highlights_data, 1):
            print(f"[{i}/{len(highlights_data)}] Processing clip from {os.path.basename(video_path)} ({start_time:.1f}s - {end_time:.1f}s)...")
            
            # Load and extract clip
            clip = VideoFileClip(video_path).subclip(start_time, end_time)
            clip_duration = clip.duration
            
            # Get crop coordinates for this segment
            crop_params = get_crop_coordinates(video_path, start_time, end_time)
            
            # Crop to vertical format
            cropped_clip = clip.crop(
                x1=crop_params['x1'],
                y1=crop_params['y1'],
                width=crop_params['width'],
                height=crop_params['height']
            )
            
            # Resize to standard vertical format (1080x1920)
            cropped_clip = cropped_clip.resize(height=1920)
            
            processed_clips.append(cropped_clip)
            
            # Track subtitles with adjusted timestamps
            # Note: We'll generate subtitles for the entire compilation later
            cumulative_time += clip_duration
            
            print(f"  ✓ Processed clip {i}: {clip_duration:.1f}s")
        
        # Concatenate all clips
        print("\nConcatenating clips...")
        final_clip = concatenate_videoclips(processed_clips, method="compose")
        
        print(f"Total compilation duration: {final_clip.duration:.1f}s")
        
        # Generate subtitles for the entire compilation
        # Extract audio from final clip
        print("\nGenerating subtitles...")
        temp_audio = "temp_compilation_audio.mp3"
        final_clip.audio.write_audiofile(temp_audio, logger=None)
        
        # Import subtitler
        from subtitler import generate_subtitles
        subtitles = generate_subtitles(temp_audio)
        
        # Clean up temp audio
        if os.path.exists(temp_audio):
            os.remove(temp_audio)
        
        # Add subtitles to final video
        if subtitles:
            print(f"Adding {len(subtitles)} subtitle segments...")
            subtitle_clips = []
            
            for sub in subtitles:
                start = sub['start']
                end = sub['end']
                
                if start >= final_clip.duration:
                    continue
                if end > final_clip.duration:
                    end = final_clip.duration
                if start >= end:
                    continue
                
                # Create text clip
                try:
                    txt_clip = TextClip(
                        sub['text'],
                        fontsize=70,
                        color='yellow',
                        stroke_color='black',
                        stroke_width=2,
                        font='Arial-Bold',
                        method='caption',
                        size=(final_clip.w * 0.8, None)
                    )
                    txt_clip = txt_clip.set_position(('center', 'bottom')).set_start(start).set_duration(end - start)
                    subtitle_clips.append(txt_clip)
                except Exception as e:
                    print(f"Warning: Could not create subtitle: {e}")
                    continue
            
            if subtitle_clips:
                final_video = CompositeVideoClip([final_clip] + subtitle_clips)
            else:
                final_video = final_clip
        else:
            final_video = final_clip
        
        # Write output
        print(f"\nWriting final video to {output_file}...")
        final_video.write_videofile(
            output_file,
            codec='libx264',
            audio_codec='aac',
            fps=30,
            preset='medium'
        )
        
        print(f"\n{'='*60}")
        print(f"✓ Compilation short created successfully: {output_file}")
        print(f"  Duration: {final_video.duration:.1f}s")
        print(f"  Clips: {len(processed_clips)}")
        print(f"{'='*60}\n")
        
        return output_file
        
    except Exception as e:
        print(f"\n✗ Error creating compilation short: {e}")
        import traceback
        traceback.print_exc()
        return None
