import discord


class DiscordUtils:
    PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
    JPEG_SIGNATURE = b"\xff\xd8\xff"
    EXTENSION_BY_IMAGE_TYPE = {
        "png": ".png",
        "jpeg": ".jpg",
        "webp": ".webp",
    }
    CONTENT_TYPE_BY_IMAGE_TYPE = {
        "png": "image/png",
        "jpeg": "image/jpeg",
        "webp": "image/webp",
    }

    @staticmethod
    def is_button_from_interaction_user(
        custom_id: str, interaction: discord.Interaction
    ) -> bool:
        interaction_custom_id = (
            interaction.data.get("custom_id", "") if interaction.data else ""
        )
        if not interaction_custom_id.startswith(custom_id):
            return False
        return True

    @staticmethod
    def is_from_interaction_user(
        message: discord.Message, interaction: discord.Interaction
    ) -> bool:
        if message.author.id != interaction.user.id:
            return False
        if message.channel.id != interaction.channel.id:
            return False
        return True

    @staticmethod
    def get_image_attachment(message: discord.Message) -> discord.Attachment | None:
        if not message.attachments:
            return None
        return message.attachments[0]

    @staticmethod
    def sniff_image_type(image_bytes: bytes) -> str | None:
        if not image_bytes:
            return None
        if image_bytes.startswith(DiscordUtils.PNG_SIGNATURE):
            return "png"
        if image_bytes.startswith(DiscordUtils.JPEG_SIGNATURE):
            return "jpeg"
        if (
            len(image_bytes) >= 12
            and image_bytes[:4] == b"RIFF"
            and image_bytes[8:12] == b"WEBP"
        ):
            return "webp"
        return None

    @staticmethod
    def filename_for_image_type(filename: str | None, image_type: str) -> str:
        extension = DiscordUtils.EXTENSION_BY_IMAGE_TYPE[image_type]
        if not filename:
            return f"meme{extension}"
        base_name = filename.rsplit(".", 1)[0] if "." in filename else filename
        if not base_name:
            base_name = "meme"
        return f"{base_name}{extension}"

    @staticmethod
    def content_type_for_image_type(image_type: str) -> str:
        return DiscordUtils.CONTENT_TYPE_BY_IMAGE_TYPE[image_type]

    @staticmethod
    def build_view(
        buttons: list[discord.ui.Button], timeout: float | None = 180
    ) -> discord.ui.View:
        view = discord.ui.View(timeout=timeout)
        for button in buttons:
            view.add_item(button)
        return view
