import argparse
import contextlib
import importlib
import io
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import instaloader
import main


class DownloaderTests(unittest.TestCase):
    def test_import_never_starts_a_download(self):
        with patch.object(instaloader, "Instaloader") as loader, patch.object(instaloader.Profile, "from_username") as fetch:
            importlib.reload(main)
            loader.assert_not_called()
            fetch.assert_not_called()

    def test_normalizes_handle_and_rejects_urls_and_path_fragments(self):
        self.assertEqual(main.normalize_username(" @some.user_1 "), "some.user_1")
        for value in ["", ".", "..", "../name", "https://instagram.com/name", "@bad/name", "a" * 31, "name with spaces"]:
            with self.subTest(value=value), self.assertRaises(argparse.ArgumentTypeError):
                main.normalize_username(value)

    def test_timeout_validation(self):
        self.assertEqual(main.positive_timeout("2.5"), 2.5)
        for value in ["0", "-1", "NaN", "inf", "601", "text"]:
            with self.subTest(value=value), self.assertRaises(argparse.ArgumentTypeError):
                main.positive_timeout(value)

    def test_download_uses_configured_folder_and_closes_loader(self):
        with tempfile.TemporaryDirectory() as folder, patch.object(instaloader, "Instaloader") as factory, patch.object(instaloader.Profile, "from_username") as fetch:
            loader = factory.return_value.__enter__.return_value
            fetch.return_value.username = "some.user"
            destination = main.download_instagram_profile_picture("@some.user", Path(folder) / "{photos}", 7)
            self.assertEqual(destination, Path(folder).resolve() / "{photos}" / "some.user")
            self.assertTrue(destination.parent.is_dir())
            self.assertEqual(factory.call_args.kwargs["request_timeout"], 7)
            self.assertIn("{{photos}}/{profile}", factory.call_args.kwargs["dirname_pattern"])
            fetch.assert_called_once_with(loader.context, "some.user")
            loader.download_profilepic.assert_called_once_with(fetch.return_value)
            factory.return_value.__exit__.assert_called_once()

    def test_network_failure_closes_loader(self):
        with tempfile.TemporaryDirectory() as folder, patch.object(instaloader, "Instaloader") as factory, patch.object(instaloader.Profile, "from_username", side_effect=instaloader.ConnectionException("unavailable")):
            with self.assertRaises(instaloader.ConnectionException):
                main.download_instagram_profile_picture("some.user", Path(folder))
            factory.return_value.__exit__.assert_called_once()

    def test_cli_failure_has_nonzero_status_and_no_success_message(self):
        out, err = io.StringIO(), io.StringIO()
        with patch.object(main, "download_instagram_profile_picture", side_effect=instaloader.ConnectionException("unavailable")), contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            self.assertEqual(main.main(["some.user"]), 1)
        self.assertEqual(out.getvalue(), "")
        self.assertIn("Download failed", err.getvalue())

    def test_cli_success_and_interrupt(self):
        with patch.object(main, "download_instagram_profile_picture", return_value=Path("downloads/some.user")), contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(main.main(["some.user"]), 0)
        self.assertIn("downloads/some.user", out.getvalue())
        with patch.object(main, "download_instagram_profile_picture", side_effect=KeyboardInterrupt), contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(main.main(["some.user"]), 130)


if __name__ == "__main__":
    unittest.main()
