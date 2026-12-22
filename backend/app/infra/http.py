from http.client import HTTPException
from urllib.request import urlopen


def fetch(url: str) -> bytes:
    """Download a URL. Every network or HTTP failure is raised as OSError."""
    try:
        with urlopen(url, timeout=60) as response:
            content: bytes = response.read()
    except HTTPException as error:
        raise OSError(f"the download was interrupted: {error}") from error
    return content
