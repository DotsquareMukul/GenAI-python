from youtube_transcript_api import YouTubeTranscriptApi
from youtube_transcript_api.formatters import TextFormatter


from urllib.parse import urlparse, parse_qs


from urllib.parse import urlparse, parse_qs
import requests


def extract_video_id(url: str) -> str:
    """
    Supports:
    https://youtu.be/VIDEO_ID
    https://www.youtube.com/watch?v=VIDEO_ID
    https://www.youtube.com/embed/VIDEO_ID
    """
    parsed = urlparse(url)

    if parsed.hostname == "youtu.be":
        return parsed.path[1:]

    if parsed.hostname in ("www.youtube.com", "youtube.com", "m.youtube.com"):
        if parsed.path == "/watch":
            return parse_qs(parsed.query)["v"][0]

        if parsed.path.startswith("/embed/"):
            return parsed.path.split("/")[2]

    raise ValueError("Invalid YouTube URL")


def get_video_info(url: str) -> dict:
    """
    Returns video_id and video title for a given YouTube URL.
    Uses YouTube's oEmbed endpoint (no API key required).
    """
    video_id = extract_video_id(url)

    oembed_url = "https://www.youtube.com/oembed"
    params = {"url": f"https://www.youtube.com/watch?v={video_id}", "format": "json"}

    response = requests.get(oembed_url, params=params, timeout=5)
    response.raise_for_status()
    data = response.json()

    return {
        "video_id": video_id,
        "title": data.get("title"),
    }

def get_youtube_transcript(video_id: str, languages=("en", "en-US")) -> str:
    """
    Fetch transcript for a YouTube video.

    Args:
        video_id: YouTube video ID (e.g. dQw4w9WgXcQ)
        languages: Preferred transcript languages.

    Returns:
        Plain text transcript.
    """

    try:
        transcript = YouTubeTranscriptApi().fetch(
            video_id,
            languages=list(languages)
        )

        formatter = TextFormatter()
        return formatter.format_transcript(transcript)

    except Exception as e:
        raise RuntimeError(f"Unable to fetch transcript: {e}")