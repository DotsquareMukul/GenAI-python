from youtube_transcript_api import YouTubeTranscriptApi
from youtube_transcript_api.formatters import TextFormatter


from urllib.parse import urlparse, parse_qs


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

    if parsed.hostname in (
        "www.youtube.com",
        "youtube.com",
        "m.youtube.com",
    ):
        if parsed.path == "/watch":
            return parse_qs(parsed.query)["v"][0]

        if parsed.path.startswith("/embed/"):
            return parsed.path.split("/")[2]

    raise ValueError("Invalid YouTube URL")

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