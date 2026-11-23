from urllib.parse import quote

from django.conf import settings
from django.utils import timezone
from django.utils.html import escape

# Pages where training content is not shown: no watermark or copy blocking there.
UNPROTECTED_PREFIXES = ("/manage/", "/login/", "/logout/", "/password/", "/django-admin/")


def _tile(lines):
    """A faint diagonal name tile, repeated across protected pages (shows on any screenshot or photo)."""
    text = "".join(f'<tspan x="24" dy="{0 if i == 0 else 20}">{escape(t)}</tspan>' for i, t in enumerate(lines))
    svg = ('<svg xmlns="http://www.w3.org/2000/svg" width="520" height="300">'
           '<text y="170" transform="rotate(-24 260 150)" font-family="Inter,Arial,sans-serif" font-size="14" '
           f'font-weight="600" fill="#5B6E70" fill-opacity="0.13">{text}</text></svg>')
    return "data:image/svg+xml," + quote(svg, safe="")


def portal(request):
    user = getattr(request, "user", None)
    is_eval = False
    ctx = {"PORTAL_NAME": settings.PORTAL_NAME}
    if user is not None and user.is_authenticated:
        prof = getattr(user, "profile", None)
        is_eval = bool(prof and prof.is_evaluator) or user.is_staff
        if prof and not prof.must_change_password and not request.path.startswith(UNPROTECTED_PREFIXES):
            now = timezone.localtime()
            name = prof.display_name
            ctx.update({
                "protect": True,
                "wm_name": name,
                "wm_email": user.email,
                "wm_when": now.strftime("%d %b %Y, %H:%M"),
                "wm_tile": _tile([f"{name} · {user.email}", f"{now:%d %b %Y} · BillingFreedom® confidential"]),
            })
    ctx["is_evaluator"] = is_eval
    return ctx
