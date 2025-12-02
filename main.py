import os
import argparse
from downloader import get_channel_latest_videos, download_multiple_videos
from analyzer import analyze_video, rank_highlights, select_best_highlights
from editor import create_compilation_short

def main():
    parser = argparse.ArgumentParser(
        description="AI YouTube Shorts Generator - Automatic Compilation from Channel",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Process ElRubius channel, 5 latest videos, create 60s compilation
  python main.py "https://www.youtube.com/@elrubiusOMG"
  
  # Specify custom settings
  python main.py "https://www.youtube.com/@elrubiusOMG" --num-videos 3 --duration 45
        """
    )
    parser.add_argument("channel_url", help="YouTube Channel URL (e.g., https://www.youtube.com/@elrubiusOMG)")
    parser.add_argument("--num-videos", type=int, default=5, help="Number of latest videos to analyze (default: 5)")
    parser.add_argument("--duration", type=int, default=60, help="Target compilation duration in seconds (default: 60)")
    parser.add_argument("--output", default="compilation_short.mp4", help="Output filename (default: compilation_short.mp4)")
    parser.add_argument("--max-per-video", type=int, default=2, help="Max clips from same video (default: 2)")
    
    args = parser.parse_args()
    
    print(f"\n{'='*70}")
    print(f"  AI YOUTUBE SHORTS GENERATOR - AUTOMATIC COMPILATION")
    print(f"{'='*70}\n")
    print(f"Channel: {args.channel_url}")
    print(f"Videos to analyze: {args.num_videos}")
    print(f"Target duration: {args.duration}s")
    print(f"Output file: {args.output}")
    print(f"\n{'='*70}\n")
    
    # Step 1: Fetch latest videos from channel
    print("STEP 1: Fetching latest videos from channel...")
    print("-" * 70)
    video_urls = get_channel_latest_videos(args.channel_url, max_videos=args.num_videos)
    
    if not video_urls:
        print("\n✗ No videos found. Please check the channel URL.")
        return
    
    print(f"\n✓ Found {len(video_urls)} videos\n")
    
    # Step 2: Download videos
    print("STEP 2: Downloading videos...")
    print("-" * 70)
    video_paths = download_multiple_videos(video_urls)
    
    if not video_paths:
        print("\n✗ Failed to download videos.")
        return
    
    print(f"\n✓ Downloaded {len(video_paths)} videos\n")
    
    # Step 3: Analyze all videos and collect highlights
    print("STEP 3: Analyzing videos for highlights...")
    print("-" * 70)
    all_ranked_highlights = []
    
    for i, video_path in enumerate(video_paths, 1):
        print(f"\n[{i}/{len(video_paths)}] Analyzing {os.path.basename(video_path)}...")
        
        # Find highlights
        highlights = analyze_video(video_path)
        
        if highlights:
            # Rank highlights
            ranked = rank_highlights(video_path, highlights)
            all_ranked_highlights.extend(ranked)
            print(f"  ✓ Found and ranked {len(highlights)} highlights")
        else:
            print(f"  ⚠ No highlights found in this video")
    
    if not all_ranked_highlights:
        print("\n✗ No highlights found in any video.")
        return
    
    print(f"\n✓ Total highlights collected: {len(all_ranked_highlights)}\n")
    
    # Step 4: Select best highlights for compilation
    print("STEP 4: Selecting best highlights for compilation...")
    print("-" * 70)
    selected_highlights = select_best_highlights(
        all_ranked_highlights,
        target_duration=args.duration,
        max_from_same_video=args.max_per_video
    )
    
    if not selected_highlights:
        print("\n✗ Could not select enough highlights for compilation.")
        return
    
    print(f"\n✓ Selected {len(selected_highlights)} clips for compilation\n")
    
    # Step 5: Create compilation short
    print("STEP 5: Creating compilation short...")
    print("-" * 70)
    output_file = create_compilation_short(selected_highlights, output_file=args.output)
    
    if output_file:
        print(f"\n{'='*70}")
        print(f"  ✓ SUCCESS!")
        print(f"{'='*70}")
        print(f"\nCompilation short saved to: {output_file}")
        print(f"\nYou can now upload this to YouTube Shorts!\n")
    else:
        print("\n✗ Failed to create compilation short.")

if __name__ == "__main__":
    main()
