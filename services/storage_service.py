import uuid
from urllib.parse import quote, unquote, urlparse

from firebase_admin import storage
from PIL import Image, UnidentifiedImageError


class StorageService:
    """Stores product images in Firebase Storage using Firebase download tokens."""

    ALLOWED_FORMATS = {"JPEG": "image/jpeg", "PNG": "image/png", "WEBP": "image/webp"}

    def __init__(self):
        self.bucket = storage.bucket()

    def upload_image(self, uploaded_file) -> str:
        raw = uploaded_file.getvalue()
        try:
            image = Image.open(uploaded_file)
            image.verify()
            image = Image.open(uploaded_file)
        except (UnidentifiedImageError, OSError):
            raise ValueError("The uploaded file is not a valid image.")

        content_type = self.ALLOWED_FORMATS.get(image.format)
        if not content_type:
            raise ValueError("Only JPG, PNG and WEBP images are supported.")

        extension = {"image/jpeg": "jpg", "image/png": "png", "image/webp": "webp"}[content_type]
        object_name = f"electric_bikes/{uuid.uuid4().hex}.{extension}"
        download_token = str(uuid.uuid4())

        blob = self.bucket.blob(object_name)
        blob.metadata = {"firebaseStorageDownloadTokens": download_token}
        blob.upload_from_string(raw, content_type=content_type)

        encoded_object = quote(object_name, safe="")
        return (
            f"https://firebasestorage.googleapis.com/v0/b/{self.bucket.name}"
            f"/o/{encoded_object}?alt=media&token={download_token}"
        )

    def delete_image(self, image_url: str) -> None:
        parsed = urlparse(image_url)
        if parsed.netloc != "firebasestorage.googleapis.com":
            raise ValueError("Refusing to delete an image outside this Firebase Storage bucket.")
        parts = parsed.path.split("/o/", 1)
        if len(parts) != 2 or not parts[1].startswith(quote("electric_bikes/", safe="")):
            raise ValueError("Invalid product image URL.")
        object_name = unquote(parts[1])
        blob = self.bucket.blob(object_name)
        if blob.exists():
            blob.delete()
