# Instagram Profile Picture Downloader

A small command-line tool that downloads an available Instagram profile picture using [Instaloader](https://instaloader.github.io/).

## Setup

Requires Python 3.10 or later.

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

On Windows, activate the environment with `.venv\Scripts\Activate.ps1` in PowerShell.

## Usage

```sh
python main.py some.username
python main.py @some.username --output-dir ./pictures --timeout 15
```

Pictures are stored in a subfolder named after the profile under the output directory, which defaults to `downloads/`. Instaloader determines the picture filename. Existing files are handled by Instaloader, so a repeated run may reuse an already downloaded image.

The tool accepts a username, not a profile URL. Importing `main` does not start a download. Network requests have a configurable timeout and a single connection attempt. Instagram may require authentication or limit requests; this CLI does not manage login sessions or bypass access restrictions.

Exit codes: `0` for success, `1` for a download/filesystem error, `2` for invalid command-line arguments, and `130` for cancellation.

## Tests

```sh
python -m unittest discover -s tests -v
```

Tests use mocks and temporary directories. They make no requests to Instagram. GitHub Actions installs the declared dependency and runs the tests on Python 3.10 and 3.13.
