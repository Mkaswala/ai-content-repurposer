import sys
from pathlib import Path
from unittest.mock import MagicMock, patch

sys.path.append(str(Path(__file__).resolve().parent.parent))

from src.youtube_utils import extract_video_id, get_youtube_transcript


def test_extract_video_id_standard_url():
    url = "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
    assert extract_video_id(url) == "dQw4w9WgXcQ"


def test_extract_video_id_share_url():
    url = "https://youtu.be/dQw4w9WgXcQ"
    assert extract_video_id(url) == "dQw4w9WgXcQ"


def test_extract_video_id_shorts_url():
    url = "https://youtube.com/shorts/dQw4w9WgXcQ"
    assert extract_video_id(url) == "dQw4w9WgXcQ"


def test_extract_video_id_invalid_url():
    url = "https://example.com"
    assert extract_video_id(url) is None


@patch("src.youtube_utils.yt_dlp.YoutubeDL")
@patch("src.youtube_utils.requests.get")
def test_get_youtube_transcript_ytdlp_success(mock_get, mock_ytdlp):
    # Mock yt-dlp extracting info
    mock_instance = MagicMock()
    mock_ytdlp.return_value.__enter__.return_value = mock_instance
    mock_instance.extract_info.return_value = {
        "title": "Test Video",
        "subtitles": {
            "en": [
                {"ext": "json3", "url": "https://fakeurl.com/json3"}
            ]
        }
    }
    
    # Mock requests getting the json3 content
    mock_resp = MagicMock()
    mock_resp.status_code = 200
    mock_resp.json.return_value = {
        "events": [
            {"segs": [{"utf8": "hello"}]},
            {"segs": [{"utf8": "world"}]},
        ]
    }
    mock_get.return_value = mock_resp
    
    url = "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
    transcript = get_youtube_transcript(url)
    assert transcript == "hello world"


@patch("src.youtube_utils.yt_dlp.YoutubeDL")
@patch("src.youtube_utils.YouTubeTranscriptApi.list_transcripts")
def test_get_youtube_transcript_fallback_success(mock_list_transcripts, mock_ytdlp):
    # Mock yt-dlp failing
    mock_ytdlp.side_effect = Exception("yt-dlp failed")
    
    # Mock fallback youtube-transcript-api succeeding
    mock_transcript_obj = MagicMock()
    mock_transcript_obj.fetch.return_value = [
        {"text": "fallback"},
        {"text": "success"},
    ]
    
    mock_list_obj = MagicMock()
    mock_list_obj.find_transcript.return_value = mock_transcript_obj
    mock_list_transcripts.return_value = mock_list_obj
    
    url = "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
    transcript = get_youtube_transcript(url)
    assert transcript == "fallback success"
