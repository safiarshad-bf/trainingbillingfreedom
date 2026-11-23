from functools import wraps

from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied


def staff_required(view):
    @login_required
    @wraps(view)
    def wrapper(request, *a, **kw):
        if not request.user.is_staff:
            raise PermissionDenied
        return view(request, *a, **kw)
    return wrapper


def evaluator_required(view):
    @login_required
    @wraps(view)
    def wrapper(request, *a, **kw):
        prof = getattr(request.user, "profile", None)
        if not (request.user.is_staff or (prof and prof.is_evaluator)):
            raise PermissionDenied
        return view(request, *a, **kw)
    return wrapper


def can_review(reviewer, trainee):
    """Admins review everyone; evaluators review the trainees assigned to them."""
    if reviewer.is_staff:
        return True
    prof = getattr(reviewer, "profile", None)
    return bool(prof and prof.is_evaluator and getattr(trainee, "profile", None) and trainee.profile.supervisor_id == reviewer.id)
