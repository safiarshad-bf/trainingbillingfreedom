"""Send new employees through: change temporary password -> complete profile -> confidentiality agreement -> trainings."""
from django.shortcuts import redirect
from django.urls import reverse

from .models import Profile


def needs_agreement(user, profile):
    """Employees accept the training confidentiality agreement once. Admins are not asked."""
    return not user.is_staff and not profile.agreement_accepted_at

OPEN_PREFIXES = ("/static/", "/logout", "/login", "/django-admin/")


class OnboardingMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        user = getattr(request, "user", None)
        if user is not None and user.is_authenticated and not request.path.startswith(OPEN_PREFIXES):
            profile, _ = Profile.objects.get_or_create(user=user)
            pw_url, prof_url = reverse("password_change"), reverse("profile")
            if profile.must_change_password and request.path != pw_url:
                return redirect(pw_url)
            if not profile.must_change_password and not profile.profile_complete and request.path not in (pw_url, prof_url):
                return redirect(prof_url)
            agr_url = reverse("agreement")
            if (not profile.must_change_password and profile.profile_complete and needs_agreement(user, profile)
                    and request.path not in (pw_url, prof_url, agr_url)):
                return redirect(agr_url)
        return self.get_response(request)
