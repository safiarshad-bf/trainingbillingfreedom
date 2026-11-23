"""Certificate rendering (US Letter landscape, 3300 x 2550 px = 300 dpi) as PNG or PDF, with Pillow only."""
import io
from datetime import timedelta, timezone as dt_timezone
from pathlib import Path

from django.conf import settings
from PIL import Image, ImageDraw, ImageFont

ASSETS = Path(__file__).resolve().parent / "assets"
FONT = {k: str(ASSETS / "fonts" / f) for k, f in {
    "r": "Inter-400.ttf", "m": "Inter-500.ttf", "sb": "Inter-600.ttf", "b": "Inter-700.ttf", "xb": "Inter-800.ttf",
    "display": "Fraunces-600.ttf"}.items()}
TEAL, CORAL, CORAL_INK, INK, MUTED, LINE = "#004952", "#FF8D6E", "#B9441F", "#10282C", "#53686B", "#D6E2DF"
W, H = 3300, 2550


def _f(kind, size):
    return ImageFont.truetype(FONT[kind], size)


def _center(d, text, y, font, fill, spacing=0):
    if spacing:
        widths = [d.textlength(ch, font=font) for ch in text]
        total = sum(widths) + spacing * (len(text) - 1)
        x = (W - total) / 2
        for ch, w in zip(text, widths):
            d.text((x, y), ch, font=font, fill=fill, anchor="ls")
            x += w + spacing
    else:
        d.text((W / 2, y), text, font=font, fill=fill, anchor="ms")


def _wrap(d, text, font, max_w):
    words, lines, line = text.split(), [], ""
    for w in words:
        t = (line + " " + w).strip()
        if d.textlength(t, font=font) > max_w and line:
            lines.append(line)
            line = w
        else:
            line = t
    if line:
        lines.append(line)
    return lines


def _local(dt, offset_min):
    if offset_min is None:
        from django.utils import timezone
        return timezone.localtime(dt), timezone.localtime(dt).strftime("%z")
    tz = dt_timezone(timedelta(minutes=offset_min))
    return dt.astimezone(tz), None


def build_image(cert):
    img = Image.new("RGB", (W, H), "#EEF4F2")
    d = ImageDraw.Draw(img)
    d.rectangle([110, 110, W - 110, H - 110], fill="white", outline=TEAL, width=16)
    d.rectangle([150, 150, W - 150, H - 150], outline=CORAL, width=4)
    for x, y in [(150, 150), (W - 150, 150), (150, H - 150), (W - 150, H - 150)]:
        d.ellipse([x - 14, y - 14, x + 14, y + 14], fill=TEAL)
    try:
        logo = Image.open(ASSETS / "logo.png").convert("RGBA")
        lw = 820
        logo = logo.resize((lw, round(logo.height * lw / logo.width)), Image.LANCZOS)
        img.paste(logo, ((W - lw) // 2, 280), logo)
    except Exception:
        pass
    _center(d, "CERTIFICATE OF COMPLETION", 590, _f("xb", 50), CORAL_INK, spacing=14)
    title = cert.course_title
    tf = _f("display", 118)
    while d.textlength(title, font=tf) > W - 600 and tf.size > 70:
        tf = _f("display", tf.size - 6)
    _center(d, title, 760, tf, TEAL)
    _center(d, "This certifies that", 930, _f("r", 54), MUTED)
    nf = _f("display", 200)
    while d.textlength(cert.employee_name, font=nf) > W - 800 and nf.size > 90:
        nf = _f("display", nf.size - 6)
    _center(d, cert.employee_name, 1150, nf, INK)
    d.line([W / 2 - 900, 1210, W / 2 + 900, 1210], fill=CORAL, width=5)
    y = 1300
    if cert.team_label:
        _center(d, cert.team_label, y, _f("m", 50), MUTED)
        y += 90
    else:
        y += 20
    body = (f"has completed the {settings.PORTAL_COMPANY.split(' LLC')[0]} training “{cert.course_title}” and met every "
            f"requirement, including the final assessment.")
    for line in _wrap(d, body, _f("r", 56), 2300):
        _center(d, line, y, _f("r", 56), INK)
        y += 82
    y += 40
    if cert.score_text:
        txt = f"Assessment score: {cert.score_text}"
        sf = _f("b", 52)
        sw = d.textlength(txt, font=sf) + 110
        d.rounded_rectangle([W / 2 - sw / 2, y - 62, W / 2 + sw / 2, y + 34], radius=48, fill="#E2F3EC")
        _center(d, txt, y + 2, sf, "#0D7356")
    local, _ = _local(cert.issued_at, cert.utc_offset_minutes)
    off = cert.utc_offset_minutes if cert.utc_offset_minutes is not None else int(local.utcoffset().total_seconds() // 60)
    utc = f"UTC{'+' if off >= 0 else '-'}{abs(off) // 60:02d}:{abs(off) % 60:02d}"
    cols = [("DATE OF COMPLETION", local.strftime("%B %d, %Y").replace(" 0", " ")),
            ("TIME STAMP", f"{local.strftime('%I:%M:%S %p')} ({utc})"),
            ("CERTIFICATE ID", cert.code)]
    cy, cw = 2010, 860
    x0 = W / 2 - cw * 1.5
    d.line([x0, cy - 120, x0 + cw * 3, cy - 120], fill=LINE, width=3)
    for i, (k, v) in enumerate(cols):
        cx = x0 + cw * i + cw / 2
        kf = _f("b", 36)
        widths = [d.textlength(ch, font=kf) for ch in k]
        total = sum(widths) + 6 * (len(k) - 1)
        x = cx - total / 2
        for ch, w in zip(k, widths):
            d.text((x, cy - 40), ch, font=kf, fill=MUTED, anchor="ls")
            x += w + 6
        d.text((cx, cy + 30), v, font=_f("b", 50), fill=INK, anchor="ms")
    tzname = cert.tz_name or settings.TIME_ZONE
    d.text((x0 + cw * 1.5, cy + 85), tzname, font=_f("r", 34), fill=MUTED, anchor="ms")
    foot = f"Issued by {settings.PORTAL_COMPANY} · {settings.PORTAL_COMPANY_LOCATION}"
    if cert.renewal_due:
        foot += f"   ·   Renewal due {cert.renewal_due.strftime('%B %d, %Y').replace(' 0', ' ')}"
    _center(d, foot, 2270, _f("r", 36), MUTED)
    return img


def render_certificate(cert, fmt="pdf"):
    img = build_image(cert)
    buf = io.BytesIO()
    if fmt == "png":
        img.save(buf, "PNG", optimize=True)
    else:
        img.save(buf, "PDF", resolution=300, title=f"Certificate - {cert.employee_name}", author="BillingFreedom")
    return buf.getvalue()
