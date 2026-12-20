import pytest

from app.exceptions import InvalidHandleError
from app.monitoring_service import is_short, validate_youtube_handle_format


def test_is_short_returns_true_for_short_video():
    assert is_short("https://www.youtube.com/shorts/abc123") == True


def test_is_short_returns_false_for_normal_video():
    assert is_short("https://www.youtube.com/watch?v=abc123") == False


def test_validate_youtube_handle_format_returns_true_for_valid_handle():
    assert validate_youtube_handle_format("@veritasium") == True
    assert validate_youtube_handle_format("@abc") == True
    assert validate_youtube_handle_format("@123") == True
    assert validate_youtube_handle_format("@first_second.third") == True


def test_validate_youtube_handle_format_raises_InvalidHandleError():
    with pytest.raises(InvalidHandleError):
        validate_youtube_handle_format("@user name")

    with pytest.raises(InvalidHandleError):
        validate_youtube_handle_format("@abcdefghijklmnopqrstuvwxyz12345")

    with pytest.raises(InvalidHandleError):
        validate_youtube_handle_format("@ab")

    with pytest.raises(InvalidHandleError):
        validate_youtube_handle_format("@a")

    with pytest.raises(InvalidHandleError):
        validate_youtube_handle_format("veritasium")

    with pytest.raises(InvalidHandleError):
        validate_youtube_handle_format("@username.")
