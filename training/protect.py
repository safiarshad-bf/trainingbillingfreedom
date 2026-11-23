"""Content protection.

* Training videos and their poster images are not public files. They live outside /static/ and are only served
  to a signed-in employee who is enrolled in the course, through a link that is tied to that employee and expires.
  Requests that try to open the file directly in a browser tab (to save it) are refused.
  In production nginx sends the file (X-Accel-Redirect, with byte ranges); in development Django does.
* Optional company-PC lock: when TRAINING_ALLOWED_IPS is set, employees can only use the portal from those
  network addresses (the company computers). Admins can still sign in from anywhere.
"""
import ipaddress
import mimetypes
import re
from pathlib import Path
from urllib.parse import quote

from django.conf import settings
from django.contrib.auth import logout
from django.contrib.auth.decorators import login_required
from django.core import signing
from django.http import FileResponse, Http404, HttpResponse
from django.shortcuts import get_object_or_404, render
from django.urls import reverse

from .models import Enrollment, Module

SALT = "bf-training-video"
KINDS = ("video", "poster")
# Fetch destinations a <video> / poster image uses. "document", "iframe", "embed" etc. mean someone opened the
# link directly (to save it), which is refused. Old browsers send no header; those requests are allowed.
ALLOWED_DEST = {"", "video", "audio", "image", "track", "empty"}


# ----------------------------------------------------------------------------- where the files are
def _resolve(module, kind):
    """(absolute path, path for nginx's internal location) of a module's video or poster, or None."""
    if kind == "video" and module.video_file:
        rel = module.video_file.name
        return Path(settings.MEDIA_ROOT) / rel, "/_protected/media/" + quote(rel)
    rel = module.video_path if kind == "video" else module.poster_path
    if not rel:
        return None
    rel = rel.lstrip("/")
    if rel.startswith("training/videos/"):          # older paths written for /static/
        rel = rel[len("training/"):]
    if ".." in Path(rel).parts:
        return None
    return Path(settings.PROTECTED_ROOT) / rel, "/_protected/app/" + quote(rel)


def has_video(module):
    return bool(module.video_file or module.video_path)


def stream_urls(user, module):
    """Links for the video page. They work only for this employee and expire after VIDEO_LINK_HOURS."""
    token = signing.dumps({"u": user.pk, "m": module.pk}, salt=SALT, compress=True)
    out = {}
    for kind in KINDS:
        if _resolve(module, kind):
            out[kind] = reverse("stream", args=[module.pk, kind]) + "?t=" + token
    return out


# ----------------------------------------------------------------------------- serving
_RANGE = re.compile(r"bytes=(\d*)-(\d*)$")


def _ranged_file(request, path, content_type):
    """FileResponse with single byte-range support (video seeking) for development."""
    size = path.stat().st_size
    m = _RANGE.match(request.headers.get("Range", "").strip())
    if not m or (not m.group(1) and not m.group(2)):
        resp = FileResponse(open(path, "rb"), content_type=content_type)
        resp["Content-Length"] = str(size)
    else:
        if m.group(1):
            start = int(m.group(1))
            end = min(int(m.group(2)) if m.group(2) else size - 1, size - 1)
        else:                                       # "bytes=-500" = last 500 bytes
            start, end = max(0, size - int(m.group(2))), size - 1
        if start > end or start >= size:
            resp = HttpResponse(status=416)
            resp["Content-Range"] = f"bytes */{size}"
            return resp
        fh = open(path, "rb")
        fh.seek(start)
        length = end - start + 1
        resp = FileResponse(_limited(fh, length), status=206, content_type=content_type)
        resp["Content-Range"] = f"bytes {start}-{end}/{size}"
        resp["Content-Length"] = str(length)
    resp["Accept-Ranges"] = "bytes"
    return resp


def _limited(fh, length, chunk=256 * 1024):
    try:
        while length > 0:
            data = fh.read(min(chunk, length))
            if not data:
                break
            length -= len(data)
            yield data
    finally:
        fh.close()


@login_required
def stream(request, module_id, kind):
    if kind not in KINDS:
        raise Http404
    module = get_object_or_404(Module.objects.select_related("course"), pk=module_id)
    try:
        data = signing.loads(request.GET.get("t", ""), salt=SALT, max_age=settings.VIDEO_LINK_HOURS * 3600)
    except signing.BadSignature:                    # includes expired links
        return HttpResponse("This video link has expired. Reload the training page.", status=403, content_type="text/plain")
    if data.get("u") != request.user.pk or data.get("m") != module.pk:
        return HttpResponse("This video link belongs to someone else.", status=403, content_type="text/plain")
    if not (request.user.is_staff or Enrollment.objects.filter(user=request.user, course=module.course).exists()):
        return HttpResponse(status=403)
    if request.headers.get("Sec-Fetch-Dest", "").lower() not in ALLOWED_DEST:
        return HttpResponse("Training videos can only be watched inside the portal.", status=403, content_type="text/plain")
    found = _resolve(module, kind)
    if not found:
        raise Http404
    path, accel = found
    content_type = mimetypes.guess_type(str(path))[0] or "application/octet-stream"
    if settings.VIDEO_X_ACCEL:
        resp = HttpResponse(content_type=content_type)
        resp["X-Accel-Redirect"] = accel
    else:
        if not path.is_file():
            raise Http404
        resp = _ranged_file(request, path, content_type)
    resp["Cache-Control"] = "private, no-store"
    resp["Content-Disposition"] = "inline"
    resp["X-Robots-Tag"] = "noindex"
    return resp


# ----------------------------------------------------------------------------- company-PC lock
def _networks():
    nets = []
    for part in settings.TRAINING_ALLOWED_IPS:
        try:
            nets.append(ipaddress.ip_network(part, strict=False))
        except ValueError:
            pass
    return nets


def client_ip(request):
    ip = request.META.get("REMOTE_ADDR", "") or ""
    if settings.BEHIND_PROXY:                       # gunicorn only listens on a local socket; nginx sets X-Real-IP
        ip = request.META.get("HTTP_X_REAL_IP", "") or ip
    return ip.strip()


def valid_ip(ip):
    try:
        return str(ipaddress.ip_address(ip))
    except ValueError:
        return None


def network_allowed(request):
    nets = _networks()
    if not nets:
        return True                                 # lock is off until addresses are configured
    try:
        addr = ipaddress.ip_address(client_ip(request))
    except ValueError:
        return False
    return any(addr in n for n in nets)


def blocked_response(request):
    return render(request, "training/blocked.html", {"ip": client_ip(request)}, status=403)


class NetworkLockMiddleware:
    """Employees can use the portal only from the company computers' addresses. Admins are exempt so they can
    manage training from anywhere; the login page stays reachable so an admin can sign in."""
    OPEN = ("/static/", "/login/")

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if settings.TRAINING_ALLOWED_IPS and not request.path.startswith(self.OPEN) and not network_allowed(request):
            user = getattr(request, "user", None)
            if not (user and user.is_authenticated and user.is_staff):
                if user and user.is_authenticated:
                    logout(request)
                return blocked_response(request)
        return self.get_response(request)
