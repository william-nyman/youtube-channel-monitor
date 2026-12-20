import logging
import re
import threading
from datetime import datetime

from . import notifications, youtube_client
from .exceptions import (
    InvalidHandleError,
)
from .repositories import database
from .repositories.channel_repository import ChannelRepository
from .repositories.video_repository import VideoRepository

logger = logging.getLogger(__name__)


def is_short(link):
    return "/shorts/" in link


def validate_youtube_handle_format(handle):
    if (
        re.fullmatch("^@[A-Za-z0-9](?:[A-Za-z0-9_.-]{1,28}[A-Za-z0-9])?$", handle)
        is not None
    ):
        return True
    else:
        raise InvalidHandleError


def add_new_channel(handle):
    validate_youtube_handle_format(handle)

    channel = youtube_client.resolve_channel_handle(handle)

    with database.transaction() as connection:
        ChannelRepository(connection).save_channel(channel)

    return channel


def check_channel_for_new_videos(channel):
    logger.debug(f"Checking new videos for channel {channel.name}")

    channel_added_at = datetime.fromisoformat(channel.added_at)

    videos = youtube_client.fetch_recent_videos(channel)

    if videos is None:
        logger.info(f"No videos where found for {channel.name}")
        return

    for video in reversed(videos):
        logger.debug(
            f"Checking video {video.title} {video.link} for channel {video.name}"
        )

        published = datetime.fromisoformat(video.published)

        # Ignore videos published before monitoring of this channel started.
        if published < channel_added_at:
            continue

        with database.transaction() as connection:
            video_exists = VideoRepository(connection).video_exists(video)

        if video_exists:
            continue

        should_monitor_shorts = bool(channel.monitor_shorts)

        if not should_monitor_shorts and is_short(video.link):
            with database.transaction() as connection:
                VideoRepository(connection).save_video(video)
            logger.debug(
                f"Quietly saving short video {video.title} {video.link} for channel {video.name}"
            )

        else:
            if notifications.send_new_video_notification(video):
                with database.transaction() as connection:
                    VideoRepository(connection).save_video(video)
                logger.info(
                    f"Notification sent and video saved for new video {video.title} {video.link} for channel {video.name}"
                )


def check_for_new_videos(channels):
    threads = []
    for channel in channels:
        t = threading.Thread(target=check_channel_for_new_videos, args=(channel,))
        threads.append(t)
        t.start()

    for t in threads:
        t.join()
