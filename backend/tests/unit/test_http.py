from http.client import IncompleteRead
from unittest.mock import patch

import pytest

from app.infra.http import fetch


@pytest.mark.unit
def test_interrupted_download_is_an_oserror() -> None:
    with patch("app.infra.http.urlopen") as urlopen:
        urlopen.return_value.__enter__.return_value.read.side_effect = IncompleteRead(b"%PDF-")

        with pytest.raises(OSError, match="interrupted"):
            fetch("https://example.test/dec26.pdf")
