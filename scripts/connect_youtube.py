"""Authorize a YouTube channel using a consent URL and a local OAuth callback."""

import os
import sys


def main():
    from publish_services import channel
    account, _ = channel(connect=True)
    print(f"Connected to {account['snippet']['title']} ({account['id']}).")
    print("Set PRIYA_YOUTUBE_CHANNEL_ID to this channel ID if it is the intended channel.")


if __name__ == "__main__":
    os.umask(0o077)
    try:
        main()
    except ModuleNotFoundError as exc:
        sys.exit(f"Install requirements-publish.txt first. Missing package: {exc.name}")
    except (ValueError, OSError, KeyError) as exc:
        sys.exit(str(exc))
