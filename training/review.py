"""Evaluator pages: sign off hands-on tasks, confirm shadowing days, grade mock calls."""
from django.contrib import messages
from django.contrib.auth import get_user_model
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from .forms import mock_call_form
from .models import Enrollment, MockCallEvaluation, Scenario, ShadowLog, TaskCompletion
from .permissions import can_review, evaluator_required
from .services import enrollment_status, golive_status, refresh_completion, sync_enrollments

User = get_user_model()


def _trainees(reviewer):
    qs = User.objects.filter(is_active=True).select_related("profile")
    if not reviewer.is_staff:
        qs = qs.filter(profile__supervisor=reviewer)
    return qs.order_by("profile__full_name", "email")


@evaluator_required
def review_index(request):
    rows = []
    for u in _trainees(request.user):
        if u.id == request.user.id:
            continue
        pend_tasks = TaskCompletion.objects.filter(enrollment__user=u, employee_done_at__isnull=False, signed_off_at__isnull=True).count()
        pend_days = ShadowLog.objects.filter(enrollment__user=u, confirmed_at__isnull=True).count()
        mock_enrs = Enrollment.objects.filter(user=u, course__scenarios__isnull=False, course__is_published=True).distinct()
        mock_todo = 0
        for e in mock_enrs:
            st = enrollment_status(e)
            mock_todo += sum(p.total - p.done for p in st.parts if p.key == "mock")
        ready, _ = golive_status(u)
        rows.append({"u": u, "tasks": pend_tasks, "days": pend_days, "mock": mock_todo, "ready": ready,
                     "total": pend_tasks + pend_days})
    rows.sort(key=lambda r: (-r["total"], r["u"].profile.display_name))
    return render(request, "training/review/index.html", {"rows": rows})


def _trainee(request, user_id):
    u = get_object_or_404(User.objects.select_related("profile"), id=user_id)
    if not can_review(request.user, u):
        raise PermissionDenied
    return u


@evaluator_required
def review_trainee(request, user_id):
    u = _trainee(request, user_id)
    sync_enrollments(u)
    tasks = TaskCompletion.objects.filter(enrollment__user=u, employee_done_at__isnull=False).select_related("task", "enrollment__course").order_by("signed_off_at", "-employee_done_at")
    logs = ShadowLog.objects.filter(enrollment__user=u).select_related("enrollment__course").order_by("confirmed_at", "-date")
    mock = []
    for e in Enrollment.objects.filter(user=u, course__scenarios__isnull=False, course__is_published=True).distinct().select_related("course"):
        latest = {}
        for ev in MockCallEvaluation.objects.filter(enrollment=e).order_by("created_at"):
            latest[ev.scenario_id] = ev
        mock.append({"enr": e, "items": [{"s": s, "ev": latest.get(s.id)} for s in e.course.scenarios.all()]})
    ready, gate = golive_status(u)
    return render(request, "training/review/trainee.html", {"t": u, "tasks": tasks, "logs": logs, "mock": mock,
                                                             "ready": ready, "gate": gate})


@evaluator_required
@require_POST
def review_task(request, user_id, tc_id):
    u = _trainee(request, user_id)
    tc = get_object_or_404(TaskCompletion, id=tc_id, enrollment__user=u)
    action = request.POST.get("action")
    if action == "approve":
        tc.signed_off_by, tc.signed_off_at = request.user, timezone.now()
        tc.reviewer_note = request.POST.get("note", "")[:2000]
        tc.save()
        refresh_completion(tc.enrollment)
        messages.success(request, f"Signed off: {tc.task.title}")
    elif action == "return":
        tc.employee_done_at = None
        tc.reviewer_note = request.POST.get("note", "")[:2000] or "Please redo this task."
        tc.save()
        messages.info(request, f"Sent back: {tc.task.title}")
    return redirect("review_trainee", user_id=u.id)


@evaluator_required
@require_POST
def review_shadow(request, user_id, log_id):
    u = _trainee(request, user_id)
    log = get_object_or_404(ShadowLog, id=log_id, enrollment__user=u)
    if request.POST.get("action") == "confirm":
        log.confirmed_by, log.confirmed_at = request.user, timezone.now()
        log.save()
        refresh_completion(log.enrollment)
        messages.success(request, f"Confirmed {log.get_phase_display().split(' (')[0].lower()} day {log.date:%b %d}.")
    elif request.POST.get("action") == "reject" and not log.confirmed_at:
        log.delete()
        messages.info(request, "Day removed.")
    return redirect("review_trainee", user_id=u.id)


@evaluator_required
def grade_mock(request, user_id, scenario_id):
    u = _trainee(request, user_id)
    scenario = get_object_or_404(Scenario.objects.select_related("course"), id=scenario_id)
    enr = get_object_or_404(Enrollment, user=u, course=scenario.course)
    criteria = list(scenario.course.criteria.all())
    form = mock_call_form(criteria, request.POST or None)
    if request.method == "POST" and form.is_valid():
        scores = {str(c.id): form.cleaned_data[f"c{c.id}"] for c in criteria}
        total = sum(scores.values())
        max_total = sum(c.max_points for c in criteria)
        pct = round(100 * total / max(1, max_total))
        ev = MockCallEvaluation.objects.create(enrollment=enr, scenario=scenario, evaluator=request.user, scores=scores,
                                               total=total, max_total=max_total, percent=pct,
                                               passed=pct >= scenario.course.mock_pass_percent,
                                               comments=form.cleaned_data.get("comments", ""))
        if not enr.started_at:
            enr.started_at = timezone.now()
            enr.save(update_fields=["started_at"])
        refresh_completion(enr)
        messages.success(request, f"{scenario.title}: {pct}% — {'passed' if ev.passed else 'not passed'}.")
        return redirect("review_trainee", user_id=u.id)
    history = MockCallEvaluation.objects.filter(enrollment=enr, scenario=scenario)
    return render(request, "training/review/grade.html", {"t": u, "scenario": scenario, "form": form, "history": history,
                                                           "pass_pct": scenario.course.mock_pass_percent})
