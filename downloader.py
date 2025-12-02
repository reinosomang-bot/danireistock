import yt_dlp
import os

def get_channel_latest_videos(channel_url, max_videos=5):
    """
    Fetches the latest video URLs from a YouTube channel.
    Returns a list of video URLs.
    """
    print(f"Fetching latest {max_videos} videos from channel: {channel_url}")
    
    ydl_opts = {
        'quiet': True,
        'no_warnings': True,
        'extract_flat': True,  # Don't download, just get metadata
        'playlistend': max_videos,  # Limit number of videos
    }
    
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            # Extract channel info
            result = ydl.extract_info(channel_url, download=False)
            
            if 'entries' in result:
                # Get video URLs
                video_urls = []
                for entry in result['entries'][:max_videos]:
                    if entry:
                        video_url = f"https://www.youtube.com/watch?v={entry['id']}"
                        video_urls.append(video_url)
                        print(f"  Found: {entry.get('title', 'Unknown')}")
                
                print(f"Total videos found: {len(video_urls)}")
                return video_urls
            else:
                print("No videos found in channel.")
                return []
                
    except Exception as e:
        print(f"Error fetching channel videos: {e}")
        return []

def download_video(url, output_path="downloads"):
    """
    Downloads video and audio from YouTube using yt-dlp.
    Returns the path to the downloaded file.
    """
    if not os.path.exists(output_path):
        os.makedirs(output_path)
    
    ydl_opts = {
        'format': 'bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best',
        'outtmpl': os.path.join(output_path, '%(id)s.%(ext)s'),
        'quiet': False,
        'no_warnings': True,
    }

    print(f"Downloading {url}...")
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=True)
        filename = ydl.prepare_filename(info)
        return filename

def download_multiple_videos(video_urls, output_path="downloads"):
    """
    Downloads multiple videos from a list of URLs.
    Returns a list of downloaded file paths.
    """
    downloaded_files = []
    
    for i, url in enumerate(video_urls, 1):
        print(f"\n[{i}/{len(video_urls)}] Downloading video...")
        try:
            filepath = download_video(url, output_path)
            if filepath:
                downloaded_files.append(filepath)
        except Exception as e:
            print(f"Error downloading {url}: {e}")
            continue
    
    print(f"\nSuccessfully downloaded {len(downloaded_files)} videos.")
    return downloaded_files
