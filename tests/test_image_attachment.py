import sys
import unittest
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from modules.shared.utils.discord_utils import DiscordUtils


PNG_BYTES = b"\x89PNG\r\n\x1a\n" + b"\x00" * 8
JPEG_BYTES = b"\xff\xd8\xff" + b"\x00" * 8
WEBP_BYTES = b"RIFF" + b"\x00" * 4 + b"WEBP" + b"\x00" * 8


class ImageAttachmentTests(unittest.TestCase):
    def test_get_image_attachment_keeps_png_even_when_discord_reports_webp(self):
        attachment = SimpleNamespace(filename="foto.png", content_type="image/webp")
        message = SimpleNamespace(attachments=[attachment])

        found = DiscordUtils.get_image_attachment(message)

        self.assertIs(found, attachment)

    def test_sniff_png_bytes_with_webp_discord_labels(self):
        self.assertEqual(DiscordUtils.sniff_image_type(PNG_BYTES), "png")
        self.assertEqual(
            DiscordUtils.filename_for_image_type("foto.webp", "png"),
            "foto.png",
        )
        self.assertEqual(DiscordUtils.content_type_for_image_type("png"), "image/png")

    def test_sniff_jpeg_and_webp(self):
        self.assertEqual(DiscordUtils.sniff_image_type(JPEG_BYTES), "jpeg")
        self.assertEqual(DiscordUtils.sniff_image_type(WEBP_BYTES), "webp")

    def test_sniff_rejects_non_image_bytes(self):
        self.assertIsNone(DiscordUtils.sniff_image_type(b"not-an-image"))
        self.assertIsNone(DiscordUtils.sniff_image_type(b""))


if __name__ == "__main__":
    unittest.main()
