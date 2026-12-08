import io
from qrcode.constants import ERROR_CORRECT_L, ERROR_CORRECT_M, ERROR_CORRECT_Q, ERROR_CORRECT_H
from qrcode.image.svg import SvgPathImage
import qrcode
from PIL import Image, ImageDraw
from django.core.files.base import ContentFile
from django.core.exceptions import ValidationError
from django.core.validators import URLValidator
from django.contrib.auth.hashers import make_password

ERRORS = {"L": ERROR_CORRECT_L, "M": ERROR_CORRECT_M, "Q": ERROR_CORRECT_Q, "H": ERROR_CORRECT_H}


def safe_url(value):
    value = (value or "").strip()
    URLValidator(schemes=["http", "https"])(value)
    return value


def payload_for(kind, data):
    d = data
    if kind == "url":
        return safe_url(d.get("url") or d.get("content"))
    if kind == "text":
        value = (d.get("text") or d.get("content") or "").strip()
        if not value:
            raise ValidationError("Text is required.")
        return value
    if kind == "email":
        return f"mailto:{d.get('email', '')}?subject={d.get('subject', '')}&body={d.get('message', '')}"
    if kind == "phone":
        return "tel:" + (d.get("phone") or "")
    if kind == "sms":
        return "SMSTO:" + (d.get("phone") or "") + ":" + (d.get("message") or "")
    if kind == "wifi":
        def esc(value):
            return value.replace("\\", "\\\\").replace(";", "\\;").replace(":", "\\:").replace(",", "\\,")
        return f"WIFI:T:{d.get('encryption', 'WPA')};S:{esc(d.get('ssid', ''))};P:{esc(d.get('password', ''))};H:{'true' if d.get('hidden') else 'false'};;"
    if kind == "vcard":
        fields = ["BEGIN:VCARD", "VERSION:3.0", "FN:" + d.get("name", ""), "ORG:" + d.get("organization", ""), "TEL:" + d.get("phone", ""), "EMAIL:" + d.get("email", ""), "URL:" + d.get("website", ""), "ADR:" + d.get("address", ""), "END:VCARD"]
        return "\r\n".join(fields)
    if kind == "location":
        try:
            lat, lon = float(d.get("latitude")), float(d.get("longitude"))
        except (TypeError, ValueError):
            raise ValidationError("Valid latitude and longitude are required.")
        if not (-90 <= lat <= 90 and -180 <= lon <= 180):
            raise ValidationError("Coordinates are out of range.")
        return f"geo:{lat},{lon}"
    if kind == "event":
        return "BEGIN:VEVENT\r\nSUMMARY:" + d.get("title", "") + "\r\nLOCATION:" + d.get("location", "") + "\r\nDTSTART:" + d.get("start", "") + "\r\nDTEND:" + d.get("end", "") + "\r\nDESCRIPTION:" + d.get("description", "") + "\r\nEND:VEVENT"
    raise ValidationError("Unsupported QR type.")


def make_qr(content, settings_dict=None, fmt="PNG"):
    s = settings_dict or {}
    level = s.get("error_correction", "H" if s.get("logo_path") else "M")
    qr = qrcode.QRCode(version=None, error_correction=ERRORS.get(level, ERROR_CORRECT_M), box_size=10, border=max(4, min(16, int(s.get("border", 4)))))
    qr.add_data(content)
    qr.make(fit=True)
    fg, bg = s.get("foreground", "#111827"), s.get("background", "#FFFFFF")
    if fmt == "SVG":
        img = qr.make_image(image_factory=SvgPathImage, fill_color=fg, back_color=bg)
        out = io.BytesIO()
        img.save(out)
        return out.getvalue(), "image/svg+xml"
    img = qr.make_image(fill_color=fg, back_color=bg).convert("RGBA")
    size = max(256, min(2048, int(s.get("size", 512))))
    img = img.resize((size, size), Image.Resampling.NEAREST)
    logo = s.get("logo_path")
    if logo:
        try:
            mark = Image.open(logo).convert("RGBA")
            mark.thumbnail((size // 5, size // 5))
            x, y = (size - mark.width) // 2, (size - mark.height) // 2
            pad = 12
            ImageDraw.Draw(img).rounded_rectangle((x-pad, y-pad, x+mark.width+pad, y+mark.height+pad), radius=10, fill=bg)
            img.alpha_composite(mark, (x, y))
        except (OSError, ValueError):
            pass
    out = io.BytesIO()
    img.save(out, format="PNG")
    return out.getvalue(), "image/png"


def create_qr_record(user, kind, data, title, mode="static", settings_dict=None, destination="", password=""):
    from .models import QRCode
    if mode == "dynamic":
        destination = safe_url(destination)
        content = ""
    else:
        content = payload_for(kind, data)
    obj = QRCode.objects.create(user=user, title=(title or kind.title())[:120], qr_type=kind, content=content, qr_mode=mode, destination=destination, customization_settings=settings_dict or {}, password_hash=make_password(password) if password else "")
    rendered = obj.redirect_url if mode == "dynamic" else content
    data_bytes, _ = make_qr(rendered, settings_dict)
    obj.image.save(f"qr-{obj.pk}.png", ContentFile(data_bytes), save=True)
    return obj
