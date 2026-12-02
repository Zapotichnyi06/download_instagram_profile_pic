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

## Troubleshooting

| Symptom | What to do |
| --- | --- |
| `No module named instaloader` | Activate the virtual environment and run `python -m pip install -r requirements.txt` using the same Python interpreter that starts the script. |
| Argument error, exit code `2` | Pass a username such as `some.username` or `@some.username`. A profile URL is not accepted. Use `python main.py --help` to see the options. |
| Permission error while saving | Choose a writable destination with `--output-dir`. Quote paths containing spaces, for example `--output-dir "./my pictures"`. |
| Request timeout | Check your connection and, if needed, increase the per-request timeout with `--timeout 60`. This does not bypass Instagram restrictions. |
| Instagram rejects a request or requires login | Stop and follow Instagram's access requirements. This tool has no login/session management; repeating requests does not resolve an authentication requirement. |

When reporting a problem, include the command with a sample username, your Python version, and the error message. Remove local usernames, personal paths, and other private information from pasted output.

## Tests

```sh
python -m unittest discover -s tests -v
```

Tests use mocks and temporary directories. They make no requests to Instagram. GitHub Actions installs the declared dependency and runs the tests on Python 3.10 and 3.13.
