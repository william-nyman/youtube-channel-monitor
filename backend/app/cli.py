import argparse

from app.exceptions import (
    ChannelAlreadyExistsError,
    ChannelNotFoundError,
    ChannelNotFoundInDatabaseError,
    InvalidHandleError,
)

from . import monitoring_service
from .repositories import database
from .repositories.channel_repository import ChannelRepository


def commands():
    parser = argparse.ArgumentParser()

    subparsers = parser.add_subparsers(dest="command", required=True)

    add_parser = subparsers.add_parser(
        "add",
        help="Add a channel to monitor. Use the channels YouTube Handle as the second argument",
    )
    add_parser.add_argument("handle")

    delete_parser = subparsers.add_parser(
        "delete",
        help="Delete a channel from monitoring. Use the channels channel_id as the second argument.",
    )
    delete_parser.add_argument("channel_id")

    shorts_parser = subparsers.add_parser(
        "shorts",
        help="Chose whether to monitor shorts videos. Use channel_id is second the argument and on or off as third argument. Monitor shorts is off by defualt.",
    )
    shorts_parser.add_argument("channel_id")
    shorts_parser.add_argument("setting", choices=["on", "off"])

    subparsers.add_parser("list", help="List monitored channels.")

    args = parser.parse_args()

    if args.command == "add":
        try:
            channel = monitoring_service.add_new_channel(args.handle)
            print(f'Channel "{channel.name}" added')
        except InvalidHandleError:
            print(
                'Invalid handle. Check the spelling and try again. Must start with an "@".'
            )
        except ChannelNotFoundError:
            print(
                f"No channel found for {args.handle}. Check the spelling or try a different search."
            )
        except ChannelAlreadyExistsError:
            print("This channel already exists in the database.")

    elif args.command == "delete":
        try:
            with database.transaction() as connection:
                ChannelRepository(connection).delete_channel(args.channel_id)
            print("Deletion was successful.")
        except ChannelNotFoundInDatabaseError:
            print(
                f'No channel with the id "{args.channel_id}" was found in the database. Check your spelling and try again.'
            )

    elif args.command == "shorts":
        if args.setting == "on":
            try:
                with database.transaction() as connection:
                    ChannelRepository(connection).set_monitor_shorts(
                        args.channel_id, True
                    )
                print("Shorts are turned on.")
            except ChannelNotFoundInDatabaseError:
                print(
                    f'No channel with the id "{args.channel_id}" was found in the database. Check your spelling and try again.'
                )

        elif args.setting == "off":
            try:
                with database.transaction() as connection:
                    ChannelRepository(connection).set_monitor_shorts(
                        args.channel_id, False
                    )
                print("Shorts are turned off.")
            except ChannelNotFoundInDatabaseError:
                print(
                    f'No channel with the id "{args.channel_id}" was found in the database. Check your spelling and try again.'
                )

    elif args.command == "list":
        with database.transaction() as connection:
            channels = ChannelRepository(connection).get_channels()

        print_channels(channels)


def print_channels(channels):
    print("Channels monitored:\n")
    print(f"{'NAME': <20} {'CHANNEL ID': <30} {'MONITOR SHORTS'}")
    print("_" * 67)

    for channel in channels:
        shorts_status = "On" if channel.monitor_shorts else "Off"
        print(f"{channel.name:<20} {channel.channel_id:<30} {shorts_status}")
