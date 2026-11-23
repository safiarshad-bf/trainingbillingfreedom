"""Log in with email + password, with a simple per-email lockout after repeated failures."""
from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.auth.backends import ModelBackend
from django.core.cache import cache


def _key(email):
    return "login-fail:" + (email or "").strip().lower()


def is_locked(email):
    return cache.get(_key(email), 0) >= settings.LOGIN_MAX_FAILURES


def record_failure(email):
    k = _key(email)
    cache.set(k, cache.get(k, 0) + 1, settings.LOGIN_LOCK_SECONDS)


def clear_failures(email):
    cache.delete(_key(email))


class EmailBackend(ModelBackend):
    def authenticate(self, request, username=None, password=None, **kwargs):
        email = (kwargs.get("email") or username or "").strip().lower()
        if not email or password is None:
            return None
        User = get_user_model()
        try:
            user = User.objects.get(email__iexact=email)
        except User.DoesNotExist:
            User().set_password(password)  # equalise timing
            return None
        except User.MultipleObjectsReturned:
            user = User.objects.filter(email__iexact=email).order_by("id").first()
        if user.check_password(password) and self.user_can_authenticate(user):
            return user
        return None
