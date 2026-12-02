"""Download a profile picture with explicit CLI input and predictable exit codes."""

import argparse
from pathlib import Path
import re
import sys

import instaloader


def normalize_username(value: str) -> str:
    username = value.strip().removeprefix("@")
    if not re.fullmatch(r"[A-Za-z0-9._]{1,30}", username) or not username.strip("."):
        raise argparse.ArgumentTypeError(
            "Use an Instagram username of 1–30 letters, numbers, periods or underscores."
        )
    return username


def positive_timeout(value: str) -> float:
    try:
        timeout = float(value)
    except ValueError as error:
        raise argparse.ArgumentTypeError("Timeout must be a positive number.") from error
    if not 0 < timeout <= 600:
        raise argparse.ArgumentTypeError("Timeout must be between 0 and 600 seconds.")
    return timeout


def download_instagram_profile_picture(
    username: str, output_dir: Path = Path("downloads"), timeout: float = 30
) -> Path:
    """Download through Instaloader. Errors propagate to the caller."""
    username = normalize_username(username)
    output_dir = Path(output_dir).expanduser().resolve()
    output_dir.mkdir(parents=True, exist_ok=True)
    # Prefix with a safe literal path: braces in a user-selected parent directory
    # must not become Instaloader formatting instructions.
    pattern = str(output_dir).replace("{", "{{").replace("}", "}}") + "/{profile}"
    with instaloader.Instaloader(
        dirname_pattern=pattern,
        request_timeout=timeout,
        max_connection_attempts=1,
        quiet=True,
    ) as loader:
        profile = instaloader.Profile.from_username(loader.context, username)
        loader.download_profilepic(profile)
    return output_dir / profile.username


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Download an available Instagram profile picture.")
    parser.add_argument("username", type=normalize_username, help="Username, optionally prefixed with @")
    parser.add_argument("--output-dir", type=Path, default=Path("downloads"), help="Destination folder (default: downloads)")
    parser.add_argument("--timeout", type=positive_timeout, default=30, help="Request timeout in seconds (default: 30)")
    args = parser.parse_args(argv)
    try:
        destination = download_instagram_profile_picture(args.username, args.output_dir, args.timeout)
    except (instaloader.InstaloaderException, OSError) as error:
        print(f"Download failed: {error}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print("Download cancelled.", file=sys.stderr)
        return 130
    print(f"Profile picture saved in {destination}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
