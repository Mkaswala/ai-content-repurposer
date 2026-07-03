"""
Utilities for extracting transcripts from YouTube videos.
"""

import re
import requests
import yt_dlp
from youtube_transcript_api import YouTubeTranscriptApi, TranscriptsDisabled, NoTranscriptFound


def extract_video_id(url: str) -> str | None:
    """Extract the video ID from various formats of YouTube URLs.

    Supported formats:
    - https://www.youtube.com/watch?v=VIDEO_ID
    - https://youtu.be/VIDEO_ID
    - https://youtube.com/shorts/VIDEO_ID
    - https://youtube.com/embed/VIDEO_ID
    """
    patterns = [
        r"(?:https?://)?(?:www\.)?youtube\.com/watch\?v=([^&\s?]+)",
        r"(?:https?://)?(?:www\.)?youtu\.be/([^&\s?]+)",
        r"(?:https?://)?(?:www\.)?youtube\.com/embed/([^&\s?]+)",
        r"(?:https?://)?(?:www\.)?youtube\.com/shorts/([^&\s?]+)",
    ]
    for pattern in patterns:
        match = re.search(pattern, url)
        if match:
            return match.group(1)
    return None


def get_youtube_transcript(url: str, language_code: str = "en") -> str:
    """Fetch the transcript of a YouTube video and return it as a single string.

    Tries to retrieve subtitles/captions using yt-dlp first (highly robust against
    YouTube signature/decryption changes), falling back to youtube-transcript-api.
    
    Supports prioritizing a specific language (e.g. 'en' or 'hi') with fallback.
    """
    video_id = extract_video_id(url)
    if not video_id:
        raise ValueError(
            "Invalid YouTube URL. Please provide a valid watch, short, or share link."
        )

    # Define language fallback order based on selection
    lang_pref_map = {
        "en": ["en", "en-US", "en-GB"],
        "hi": ["hi", "hi-IN"],
    }
    
    # Initialize search list with the selected language's codes
    search_langs = list(lang_pref_map.get(language_code, [language_code]))
    
    # Append other languages as fallbacks
    for key, val in lang_pref_map.items():
        if key != language_code:
            for item in val:
                if item not in search_langs:
                    search_langs.append(item)

    # Method 1: Using yt-dlp to extract subtitles in-memory
    try:
        ydl_opts = {
            "skip_download": True,
            "writesubtitles": True,
            "writeautomaticsub": True,
            "quiet": True,
            "no_warnings": True,
        }
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)
            subs = info.get("subtitles", {}) or info.get("automatic_captions", {})

            # Search in order of preference
            target_lang = None
            for lang in search_langs:
                if lang in subs:
                    target_lang = lang
                    break
            
            # If none of the preferred languages are found, fallback to any available key
            if not target_lang and subs:
                target_lang = list(subs.keys())[0]

            if target_lang:
                formats = subs[target_lang]
                # Look for json3 format first (easy to parse JSON)
                json3_formats = [f for f in formats if f.get("ext") == "json3"]
                if json3_formats:
                    url_to_fetch = json3_formats[0]["url"]
                    resp = requests.get(url_to_fetch, timeout=10)
                    if resp.status_code == 200:
                        data = resp.json()
                        text_parts = []
                        for event in data.get("events", []):
                            for seg in event.get("segs", []):
                                utf8 = seg.get("utf8", "")
                                if utf8.strip():
                                    text_parts.append(utf8.strip())
                        full_text = " ".join(text_parts)
                        # Clean up spaces
                        full_text = re.sub(r"\s+", " ", full_text).strip()
                        if full_text:
                            return full_text
    except Exception:
        # If yt-dlp fails or there's a parsing error, proceed to fallback method
        pass

    # Method 2: Fallback to youtube-transcript-api
    try:
        transcript_list = YouTubeTranscriptApi.list_transcripts(video_id)
        
        try:
            # Attempt to find by preferred order
            transcript_obj = transcript_list.find_transcript(search_langs)
        except NoTranscriptFound:
            # Fallback to the first available transcript
            transcript_obj = next(iter(transcript_list))
            
        transcript_data = transcript_obj.fetch()
        text = " ".join([entry["text"] for entry in transcript_data])
        text = re.sub(r"\s+", " ", text).strip()
        return text
    except TranscriptsDisabled:
        raise ValueError("Transcripts are disabled for this video.")
    except NoTranscriptFound:
        raise ValueError("No transcript was found for this video.")
    except Exception as e:
        raise ValueError(f"Could not retrieve transcript from YouTube: {str(e)}")
