import base64
from io import BytesIO
from PIL import Image, ImageOps


def load_preferences(db, user_id):
    rows = db.table("employee_preferences").select("theme,reduce_motion,impact_unit,avatar").eq("user_id", user_id).execute().data
    return rows[0] if rows else {}


def save_preferences(db, user_id, values):
    db.table("employee_preferences").upsert({"user_id": user_id, **values}, on_conflict="user_id").execute()


def prepare_avatar(upload):
    if upload.size > 5 * 1024 * 1024:
        raise ValueError("Choose an image under 5 MB.")
    with Image.open(BytesIO(upload.getvalue())) as img:
        if img.format not in ("JPEG", "PNG", "WEBP") or img.width * img.height > 16000000:
            raise ValueError("Unsupported image or dimensions.")
        img = ImageOps.fit(ImageOps.exif_transpose(img).convert("RGB"), (256, 256))
        out = BytesIO()
        img.save(out, format="JPEG", quality=85)
    return base64.b64encode(out.getvalue()).decode("ascii")


def avatar_markup(value, initials):
    from html import escape
    if value and len(value) <= 150000:
        try:
            base64.b64decode(value, validate=True)
            return '<img alt="Profile picture" style="width:100%;height:100%;object-fit:cover;border-radius:50%" src="data:image/jpeg;base64,' + value + '">'
        except ValueError:
            pass
    return escape(initials)
