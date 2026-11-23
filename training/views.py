"""Employee-facing pages: login, onboarding, My training, course player, quiz, tasks, shadowing, certificates."""
import json
from datetime import timedelta

from django.contrib import messages
from django.contrib.auth import login, logout, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import PasswordChangeForm, SetPasswordForm
from django.core.cache import cache
from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.http import Http404, HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from . import auth as authx
from . import protect
from .certificates import render_certificate
from .forms import AgreementForm, LoginForm, ProfileForm, ShadowLogForm
from .models import (Attempt, Category, Certificate, Choice, Course, Enrollment, MockCallEvaluation, Module, ModuleProgress,
                     PracticalTask, Program, ProgramAssignment, Question, ShadowLog, TaskCompletion)
from .middleware import needs_agreement
from .permissions import can_review
from .services import (enrollment_status, golive_status, program_progress, refresh_completion, start_attempt,
                       sync_enrollments, videos_done)


# ----------------------------------------------------------------------------- auth & onboarding
def login_view(request):
    if request.user.is_authenticated:
        return redirect("home")
    form = LoginForm(request.POST or None)
    error = None
    if request.method == "POST" and form.is_valid():
        email = form.cleaned_data["email"].lower()
        if authx.is_locked(email):
            error = "Too many failed attempts. Wait 15 minutes, or ask your admin to reset your password."
        else:
            from django.contrib.auth import authenticate
            user = authenticate(request, email=email, password=form.cleaned_data["password"])
            if user and not user.is_staff and not protect.network_allowed(request):
                authx.clear_failures(email)
                error = ("Training opens only on your BillingFreedom® company computer. Sign in from that computer, "
                         "or ask your manager if you think this is a mistake.")
            elif user:
                authx.clear_failures(email)
                login(request, user)
                nxt = request.GET.get("next", "")
                safe = url_has_allowed_host_and_scheme(nxt, allowed_hosts={request.get_host()}, require_https=request.is_secure())
                return redirect(nxt if nxt and safe else "home")
            else:
                authx.record_failure(email)
                error = "That email and password don't match. Check for typos, or ask your admin to reset your password."
    return render(request, "training/login.html", {"form": form, "error": error})


@require_POST
def logout_view(request):
    logout(request)
    return redirect("login")


@login_required
def password_change_view(request):
    profile = request.user.profile
    FormClass = SetPasswordForm if profile.must_change_password else PasswordChangeForm
    form = FormClass(request.user, request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.save()
        update_session_auth_hash(request, form.user)
        first_time = profile.must_change_password
        profile.must_change_password = False
        profile.save(update_fields=["must_change_password"])
        messages.success(request, "Password saved.")
        return redirect("profile" if first_time and not profile.profile_complete else "home")
    return render(request, "training/password_change.html", {"form": form, "first_time": profile.must_change_password})


@login_required
def profile_view(request):
    profile = request.user.profile
    form = ProfileForm(request.POST or None, instance=profile)
    if request.method == "POST" and form.is_valid():
        p = form.save(commit=False)
        if not p.profile_completed_at:
            p.profile_completed_at = timezone.now()
        p.save()
        messages.success(request, "Profile saved.")
        return redirect("home")
    return render(request, "training/profile.html", {"form": form, "first_time": not profile.profile_complete})


@login_required
def agreement_view(request):
    """Training confidentiality agreement, accepted once (typed full name, date/time and network address are kept)."""
    profile = request.user.profile
    if not needs_agreement(request.user, profile):
        return render(request, "training/agreement.html", {"accepted": True, "profile": profile})
    form = AgreementForm(request.POST or None, full_name=profile.full_name)
    if request.method == "POST" and form.is_valid():
        profile.agreement_accepted_at = timezone.now()
        profile.agreement_signed_name = form.cleaned_data["signed_name"]
        profile.agreement_ip = protect.valid_ip(protect.client_ip(request))
        profile.save(update_fields=["agreement_accepted_at", "agreement_signed_name", "agreement_ip"])
        messages.success(request, "Thank you. Your trainings are ready.")
        return redirect("home")
    return render(request, "training/agreement.html", {"form": form, "profile": profile})


# ----------------------------------------------------------------------------- home
@login_required
def home(request):
    user = request.user
    sync_enrollments(user)
    enrs = {e.course_id: e for e in Enrollment.objects.filter(user=user).select_related("course")}
    programs = []
    for pa in ProgramAssignment.objects.filter(user=user, is_active=True).select_related("program").order_by("program__order"):
        prog = pa.program
        sections = []
        for pc in prog.program_courses.select_related("course").order_by("order"):
            c = pc.course
            enr = enrs.get(c.id)
            st = enrollment_status(enr) if (enr and c.is_published) else (enrollment_status(Enrollment(course=c)) if not c.is_published else None)
            sec = c.section or ""
            if not sections or sections[-1]["title"] != sec:
                sections.append({"title": sec, "items": []})
            sections[-1]["items"].append({"course": c, "enr": enr, "st": st})
        done, total, pct = program_progress(user, prog)
        programs.append({"program": prog, "pa": pa, "sections": sections, "done": done, "total": total, "pct": pct})
    ready, gate_items = golive_status(user)
    has_gate = any(p["program"].kind == "certification" for p in programs)
    certs = Certificate.objects.filter(enrollment__user=user)
    return render(request, "training/home.html", {"programs": programs, "ready": ready, "gate_items": gate_items,
                                                   "has_gate": has_gate, "certs": certs, "profile": user.profile})


# ----------------------------------------------------------------------------- video library
def _course_order(course):
    """Sort key: the course's place in the first program that contains it (level order, then course order)."""
    keys = [(pc.program.order, pc.order) for pc in course.program_links.all()]
    return min(keys) if keys else (999, 0)


@login_required
def library(request):
    """Every video the employee can watch, filterable by system (eClinicalWorks, athenaOne…) and searchable."""
    user = request.user
    sync_enrollments(user)
    if user.is_staff:
        courses = Course.objects.filter(is_published=True)
    else:
        courses = Course.objects.filter(is_published=True, enrollments__user=user, enrollments__is_active=True)
    courses = sorted(courses.distinct().prefetch_related("program_links__program"), key=_course_order)
    mods = list(Module.objects.filter(course__in=courses).select_related("course").prefetch_related("categories"))
    term = request.GET.get("q", "").strip()
    if term:
        t = term.lower()
        mods = [m for m in mods if t in m.title.lower() or t in m.summary.lower() or t in m.course.title.lower()]
    counts = {}
    for m in mods:
        for c in m.categories.all():
            counts[c.slug] = counts.get(c.slug, 0) + 1
    cats = [{"c": c, "n": counts.get(c.slug, 0)} for c in Category.objects.all() if counts.get(c.slug)]
    active = request.GET.get("system", "")
    if active:
        mods = [m for m in mods if any(c.slug == active for c in m.categories.all())]
    watched = set(ModuleProgress.objects.filter(enrollment__user=user, completed_at__isnull=False).values_list("module_id", flat=True))
    rank = {c.id: i for i, c in enumerate(courses)}
    mods.sort(key=lambda m: (rank.get(m.course_id, 999), m.order))
    groups = []
    for m in mods:
        if not groups or groups[-1]["course"].id != m.course_id:
            groups.append({"course": m.course, "items": []})
        groups[-1]["items"].append({"m": m, "done": m.id in watched,
                                    "poster": protect.stream_urls(user, m).get("poster") if m.poster_path else None})
    return render(request, "training/library.html", {
        "groups": groups, "cats": cats, "active": active, "term": term, "total": len(mods),
        "active_name": next((x["c"].name for x in cats if x["c"].slug == active), "")})


# ----------------------------------------------------------------------------- course
def _enrollment_for(request, slug):
    course = get_object_or_404(Course, slug=slug)
    enr = Enrollment.objects.filter(user=request.user, course=course).first()
    if not enr:
        if request.user.is_staff:   # admins can preview any course
            enr, _ = Enrollment.objects.get_or_create(user=request.user, course=course)
        else:
            raise Http404("This training isn't assigned to you.")
    if not course.is_published and not request.user.is_staff:
        raise Http404("This training isn't available yet.")
    return course, enr


@login_required
def course_view(request, slug):
    course, enr = _enrollment_for(request, slug)
    st = enrollment_status(enr)
    progress = {mp.module_id: mp for mp in ModuleProgress.objects.filter(enrollment=enr)}
    modules = [{"m": m, "done": bool(progress.get(m.id) and progress[m.id].completed_at)} for m in course.modules.prefetch_related("categories")]
    attempts = list(enr.attempts.filter(submitted_at__isnull=False))
    open_attempt = enr.attempts.filter(submitted_at__isnull=True).first()
    comps = {tc.task_id: tc for tc in TaskCompletion.objects.filter(enrollment=enr)}
    tasks = [{"t": t, "c": comps.get(t.id)} for t in course.tasks.all()]
    evals = {}
    for ev in MockCallEvaluation.objects.filter(enrollment=enr).order_by("created_at"):
        evals[ev.scenario_id] = ev
    scenarios = [{"s": s, "ev": evals.get(s.id)} for s in course.scenarios.all()]
    logs = list(ShadowLog.objects.filter(enrollment=enr))
    cert = enr.certificates.first()
    next_module = next((x["m"] for x in modules if not x["done"]), modules[0]["m"] if modules else None)
    return render(request, "training/course.html", {
        "course": course, "enr": enr, "st": st, "modules": modules, "videos_done": videos_done(enr),
        "next_module": next_module, "videos_left": sum(1 for x in modules if not x["done"]),
        "quiz_need": -(-course.quiz_length * course.pass_percent // 100),
        "attempts": attempts, "open_attempt": open_attempt, "tasks": tasks, "scenarios": scenarios,
        "logs": logs, "shadow_form": ShadowLogForm(initial={"date": timezone.localdate()}), "cert": cert,
        "criteria": list(course.criteria.all()),
        "shadow_counts": {"shadow": sum(1 for l in logs if l.phase == "shadow" and l.confirmed_at),
                          "reverse": sum(1 for l in logs if l.phase == "reverse" and l.confirmed_at)}})


@login_required
def module_view(request, slug, order):
    course, enr = _enrollment_for(request, slug)
    module = get_object_or_404(Module, course=course, order=order)
    mods = list(course.modules.all())
    idx = [m.id for m in mods].index(module.id)
    mp = ModuleProgress.objects.filter(enrollment=enr, module=module).first()
    done_ids = set(ModuleProgress.objects.filter(enrollment=enr, completed_at__isnull=False).values_list("module_id", flat=True))
    if not enr.started_at:
        enr.started_at = timezone.now()
        enr.save(update_fields=["started_at"])
    return render(request, "training/module.html", {
        "course": course, "enr": enr, "module": module, "mods": mods, "done_ids": done_ids,
        "prev": mods[idx - 1] if idx > 0 else None, "next": mods[idx + 1] if idx + 1 < len(mods) else None,
        "max_position": mp.max_position if mp else 0, "done": bool(mp and mp.completed_at),
        "src": protect.stream_urls(request.user, module) if protect.has_video(module) else {}})


@login_required
@require_POST
def api_progress(request):
    """Record continuous viewing. The client reports the furthest point reached by continuous playback;
    the server caps how fast that can grow (real time x 1.5 + 15 s; videos play at normal speed only) so the API
    can't be used to skip."""
    try:
        data = json.loads(request.body)
        module = Module.objects.select_related("course").get(id=int(data["module_id"]))
        pos = float(data.get("position", 0))
        failed_to_load = bool(data.get("error"))
    except Exception:
        return JsonResponse({"error": "bad request"}, status=400)
    enr = Enrollment.objects.filter(user=request.user, course=module.course).first()
    if not enr:
        return JsonResponse({"error": "not enrolled"}, status=403)
    mp, _ = ModuleProgress.objects.get_or_create(enrollment=enr, module=module)
    now = timezone.now()
    elapsed = (now - mp.updated_at).total_seconds() if mp.max_position else 30
    allowed = mp.max_position + elapsed * 1.5 + 15
    new_pos = min(max(mp.max_position, pos), allowed)
    dur = module.duration_seconds or float(data.get("duration") or 0)
    if dur:
        new_pos = min(new_pos, dur)
    mp.max_position = new_pos
    completed_now = False
    if not mp.completed_at and ((dur and new_pos >= dur - 3) or (failed_to_load and not dur)):
        mp.completed_at = now
        completed_now = True
    mp.save()
    if completed_now:
        refresh_completion(enr)
    return JsonResponse({"max_position": mp.max_position, "completed": bool(mp.completed_at)})


# ----------------------------------------------------------------------------- quiz
@login_required
@require_POST
def quiz_start(request, slug):
    course, enr = _enrollment_for(request, slug)
    if not course.has_quiz:
        raise Http404
    if not videos_done(enr):
        messages.error(request, "Watch every video in this training to unlock the quiz.")
        return redirect("course", slug=slug)
    att = start_attempt(enr)
    return redirect("quiz", attempt_id=att.id)


def _own_attempt(request, attempt_id):
    att = get_object_or_404(Attempt.objects.select_related("enrollment__course", "enrollment__user"), id=attempt_id)
    if att.enrollment.user_id != request.user.id:
        raise PermissionDenied
    return att


@login_required
def quiz_view(request, attempt_id):
    att = _own_attempt(request, attempt_id)
    if att.submitted_at:
        return redirect("attempt_result", attempt_id=att.id)
    c = att.enrollment.course
    need = -(-len(att.question_order) * c.pass_percent // 100)
    return render(request, "training/quiz.html", {"att": att, "course": c, "need": need})


def _q_payload(att, qid, reveal):
    q = Question.objects.prefetch_related("choices").get(id=qid)
    choices = {ch.id: ch for ch in q.choices.all()}
    order = att.choice_order.get(str(qid)) or list(choices)
    d = {"id": q.id, "text": q.text, "topic": q.topic,
         "choices": [{"id": cid, "text": choices[cid].text} for cid in order if cid in choices]}
    picked = att.answers.get(str(qid))
    if picked is not None:
        d["picked"] = picked
        if reveal:
            correct = next((c.id for c in choices.values() if c.is_correct), None)
            d.update({"correct": correct, "is_correct": picked == correct, "explanation": q.explanation})
    return d


@login_required
def api_attempt_state(request, attempt_id):
    att = _own_attempt(request, attempt_id)
    return JsonResponse({
        "submitted": bool(att.submitted_at), "total": att.total,
        "questions": [_q_payload(att, qid, True) for qid in att.question_order]})


@login_required
@require_POST
def api_answer(request, attempt_id):
    att = _own_attempt(request, attempt_id)
    if att.submitted_at:
        return JsonResponse({"error": "already submitted"}, status=400)
    try:
        data = json.loads(request.body)
        qid, cid = int(data["question_id"]), int(data["choice_id"])
    except Exception:
        return JsonResponse({"error": "bad request"}, status=400)
    if qid not in att.question_order or not Choice.objects.filter(id=cid, question_id=qid).exists():
        return JsonResponse({"error": "invalid answer"}, status=400)
    with transaction.atomic():
        att = Attempt.objects.select_for_update().get(id=att.id)
        if str(qid) not in att.answers:          # first answer counts; no changing after feedback
            att.answers[str(qid)] = cid
            att.save(update_fields=["answers"])
    correct_so_far = sum(1 for k, v in att.answers.items() if Choice.objects.filter(id=v, question_id=int(k), is_correct=True).exists())
    return JsonResponse({"question": _q_payload(att, qid, True), "answered": len(att.answers), "correct_so_far": correct_so_far})


@login_required
@require_POST
def api_finish(request, attempt_id):
    att = _own_attempt(request, attempt_id)
    if not att.submitted_at:
        if len(att.answers) < len(att.question_order):
            return JsonResponse({"error": "Answer every question first."}, status=400)
        try:
            data = json.loads(request.body or "{}")
        except Exception:
            data = {}
        correct_ids = set(Choice.objects.filter(question_id__in=att.question_order, is_correct=True).values_list("id", flat=True))
        score = sum(1 for v in att.answers.values() if v in correct_ids)
        course = att.enrollment.course
        att.score, att.percent = score, round(100 * score / max(1, att.total))
        att.passed = att.percent >= course.pass_percent
        att.submitted_at = timezone.now()
        att.tz_name = str(data.get("tz") or "")[:64]
        try:
            att.utc_offset_minutes = int(data.get("offset"))
        except (TypeError, ValueError):
            att.utc_offset_minutes = None
        att.save()
        refresh_completion(att.enrollment, att if att.passed else None)
    return JsonResponse({"redirect": f"/attempt/{att.id}/result/"})


@login_required
def attempt_result(request, attempt_id):
    att = get_object_or_404(Attempt.objects.select_related("enrollment__course", "enrollment__user"), id=attempt_id)
    if att.enrollment.user_id != request.user.id and not can_review(request.user, att.enrollment.user):
        raise PermissionDenied
    if not att.submitted_at:
        return redirect("quiz", attempt_id=att.id)
    review = [_q_payload(att, qid, True) for qid in att.question_order]
    cert = getattr(att, "certificate", None) if att.passed else None
    if att.passed and cert is None:
        cert = att.enrollment.certificates.first()
    st = enrollment_status(att.enrollment)
    return render(request, "training/result.html", {"att": att, "course": att.enrollment.course, "review": review,
                                                     "cert": cert, "st": st, "owner": att.enrollment.user})


# ----------------------------------------------------------------------------- tasks & shadowing (employee side)
@login_required
@require_POST
def task_done(request, slug, task_id):
    course, enr = _enrollment_for(request, slug)
    task = get_object_or_404(PracticalTask, id=task_id, course=course)
    tc, _ = TaskCompletion.objects.get_or_create(enrollment=enr, task=task)
    if tc.signed_off_at:
        messages.info(request, "This task is already signed off.")
    elif request.POST.get("undo"):
        tc.employee_done_at = None
        tc.save()
    else:
        tc.employee_done_at = timezone.now()
        tc.employee_note = request.POST.get("note", "")[:2000]
        tc.save()
        if not enr.started_at:
            enr.started_at = timezone.now()
            enr.save(update_fields=["started_at"])
        messages.success(request, f"“{task.title}” sent for sign-off.")
    return redirect(f"/course/{slug}/#tasks")


@login_required
@require_POST
def shadow_add(request, slug):
    course, enr = _enrollment_for(request, slug)
    form = ShadowLogForm(request.POST)
    if form.is_valid():
        log = form.save(commit=False)
        log.enrollment = enr
        if ShadowLog.objects.filter(enrollment=enr, date=log.date, phase=log.phase).exists():
            messages.error(request, "You already logged that day for this phase.")
        else:
            log.save()
            if not enr.started_at:
                enr.started_at = timezone.now()
                enr.save(update_fields=["started_at"])
            messages.success(request, "Day logged. Your evaluator will confirm it.")
    else:
        messages.error(request, "Check the date, phase and hours, then try again.")
    return redirect(f"/course/{slug}/#shadowing")


@login_required
@require_POST
def shadow_delete(request, slug, log_id):
    course, enr = _enrollment_for(request, slug)
    log = get_object_or_404(ShadowLog, id=log_id, enrollment=enr)
    if log.confirmed_at:
        messages.error(request, "Confirmed days can't be removed.")
    else:
        log.delete()
    return redirect(f"/course/{slug}/#shadowing")


# ----------------------------------------------------------------------------- certificates
@login_required
def certificate_file(request, code, fmt):
    cert = get_object_or_404(Certificate.objects.select_related("enrollment__user"), code=code)
    if cert.enrollment.user_id != request.user.id and not can_review(request.user, cert.enrollment.user):
        raise PermissionDenied
    if fmt not in ("pdf", "png"):
        raise Http404
    key = f"cert:{cert.code}:{fmt}"
    data = cache.get(key)
    if data is None:
        data = render_certificate(cert, fmt)
        cache.set(key, data, 60 * 60 * 24 * 30)
    ctype = "application/pdf" if fmt == "pdf" else "image/png"
    safe = "".join(ch for ch in cert.employee_name if ch.isalnum() or ch in " -").strip().replace(" ", "-") or "Employee"
    resp = HttpResponse(data, content_type=ctype)
    resp["Cache-Control"] = "private, max-age=86400"
    disp = "attachment" if request.GET.get("download") else "inline"
    resp["Content-Disposition"] = f'{disp}; filename="Certificate_{safe}_{cert.course_title[:40].replace(" ", "-")}_{cert.issued_at:%Y-%m-%d}.{fmt}"'
    return resp


def error_403(request, exception=None):
    return render(request, "training/error.html", {"title": "You don't have access to this page", "msg": "If you think you should, ask your admin."}, status=403)


def error_404(request, exception=None):
    return render(request, "training/error.html", {"title": "Page not found", "msg": str(exception) if exception and "assigned" in str(exception) else "Check the link, or go back to your trainings."}, status=404)
