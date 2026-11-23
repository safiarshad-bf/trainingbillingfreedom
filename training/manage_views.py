"""Admin pages: dashboard, employees, assignments, results export."""
import csv
import secrets
from datetime import date

from django.contrib import messages
from django.contrib.auth import get_user_model
from django.db.models import Q
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from .forms import AssignForm, EmployeeEditForm, EmployeeForm
from .models import (TEAMS, Attempt, Certificate, Course, Enrollment, MockCallEvaluation, Profile, Program,
                     ProgramAssignment, ProgramCourse, ShadowLog, TaskCompletion)
from .permissions import staff_required
from .services import assign_program, enrollment_status, golive_status, program_progress, sync_enrollments

User = get_user_model()
TEAM_LABELS = dict(TEAMS)


def temp_password():
    alphabet = "ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnpqrstuvwxyz23456789"
    return "BF-" + "".join(secrets.choice(alphabet) for _ in range(10))


def _employees(request):
    qs = User.objects.select_related("profile").order_by("profile__full_name", "email")
    q = request.GET.get("q", "").strip()
    team = request.GET.get("team", "")
    show = request.GET.get("show", "active")
    if q:
        qs = qs.filter(Q(email__icontains=q) | Q(profile__full_name__icontains=q))
    if team:
        qs = qs.filter(profile__team=team)
    if show == "active":
        qs = qs.filter(is_active=True)
    return qs, q, team, show


@staff_required
def dashboard(request):
    users, q, team, show = _employees(request)
    in_use = set(ProgramAssignment.objects.filter(is_active=True, user__in=users).values_list("program_id", flat=True))
    programs = [p for p in Program.objects.all() if p.id in in_use] or list(Program.objects.all())
    rows = []
    stats = {"employees": 0, "complete": 0, "overdue": 0, "pending": 0, "ready": 0, "cleared": 0}
    for u in users:
        Profile.objects.get_or_create(user=u)
        sync_enrollments(u)
        cells = []
        assigned = {pa.program_id: pa for pa in ProgramAssignment.objects.filter(user=u, is_active=True)}
        for p in programs:
            if p.id in assigned:
                done, total, pct = program_progress(u, p)
                cells.append({"assigned": True, "done": done, "total": total, "pct": pct, "due": assigned[p.id].due_date})
            else:
                cells.append({"assigned": False})
        enrs = list(Enrollment.objects.filter(user=u, is_active=True, course__is_published=True).select_related("course"))
        overdue = sum(1 for e in enrs if e.due_date and e.due_date < date.today() and not e.completed_at)
        hipaa = next((e for e in enrs if e.course.slug == "hipaa-privacy-security"), None)
        hipaa_st = enrollment_status(hipaa) if hipaa else None
        ready, _ = golive_status(u)
        rows.append({"u": u, "cells": cells, "overdue": overdue, "hipaa": hipaa_st, "ready": ready,
                     "cleared": u.profile.cleared_at, "complete": sum(1 for e in enrs if e.completed_at), "total": len(enrs)})
        stats["employees"] += 1
        stats["overdue"] += 1 if overdue else 0
        stats["ready"] += 1 if (ready and not u.profile.cleared_at) else 0
        stats["cleared"] += 1 if u.profile.cleared_at else 0
    stats["pending"] = TaskCompletion.objects.filter(employee_done_at__isnull=False, signed_off_at__isnull=True).count() + \
        ShadowLog.objects.filter(confirmed_at__isnull=True).count()
    return render(request, "training/manage/dashboard.html", {"rows": rows, "programs": programs, "stats": stats,
                                                              "q": q, "team": team, "show": show, "teams": TEAMS})


@staff_required
def employee_new(request):
    form = EmployeeForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        d = form.cleaned_data
        pw = temp_password()
        user = User.objects.create_user(username=d["email"], email=d["email"], password=pw, is_staff=d["is_admin"])
        prof, _ = Profile.objects.get_or_create(user=user)
        prof.full_name = d["full_name"].strip()
        prof.team = d["team"] or ""
        prof.supervisor = d["supervisor"]
        prof.is_evaluator = d["is_evaluator"]
        prof.must_change_password = True
        prof.save()
        for program in d["programs"]:
            assign_program(user, program, by=request.user, due_date=d["due_date"])
        request.session["new_temp_pw"] = {"email": user.email, "password": pw, "user_id": user.id}
        return redirect("manage_employee_created")
    return render(request, "training/manage/employee_new.html", {"form": form})


@staff_required
def employee_created(request):
    info = request.session.pop("new_temp_pw", None)
    if not info:
        return redirect("manage_dashboard")
    return render(request, "training/manage/employee_created.html", {"info": info, "login_url": request.build_absolute_uri("/login/")})


@staff_required
def employee_detail(request, user_id):
    u = get_object_or_404(User.objects.select_related("profile"), id=user_id)
    prof, _ = Profile.objects.get_or_create(user=u)
    sync_enrollments(u)
    edit = EmployeeEditForm(request.POST or None, initial={"full_name": prof.full_name, "team": prof.team, "supervisor": prof.supervisor,
                                                           "is_evaluator": prof.is_evaluator, "admin_notes": prof.admin_notes})
    if request.method == "POST" and request.POST.get("form") == "edit" and edit.is_valid():
        d = edit.cleaned_data
        prof.full_name, prof.team, prof.supervisor = d["full_name"].strip(), d["team"], d["supervisor"]
        prof.is_evaluator, prof.admin_notes = d["is_evaluator"], d["admin_notes"]
        prof.save()
        messages.success(request, "Employee updated.")
        return redirect("manage_employee", user_id=u.id)
    rank = {}
    for pc in ProgramCourse.objects.select_related("program").order_by("program__order", "order"):
        rank.setdefault(pc.course_id, len(rank))
    enrs = []
    for e in sorted(Enrollment.objects.filter(user=u).select_related("course"), key=lambda e: (rank.get(e.course_id, 999), e.course.title)):
        enrs.append({"e": e, "st": enrollment_status(e), "attempts": list(e.attempts.filter(submitted_at__isnull=False)),
                     "evals": list(MockCallEvaluation.objects.filter(enrollment=e).select_related("scenario"))})
    pas = ProgramAssignment.objects.filter(user=u).select_related("program")
    ready, gate = golive_status(u)
    return render(request, "training/manage/employee_detail.html", {
        "t": u, "prof": prof, "edit": edit, "enrs": enrs, "pas": pas, "ready": ready, "gate": gate,
        "programs": Program.objects.all(), "certs": Certificate.objects.filter(enrollment__user=u)})


@staff_required
@require_POST
def employee_action(request, user_id):
    u = get_object_or_404(User, id=user_id)
    prof, _ = Profile.objects.get_or_create(user=u)
    action = request.POST.get("action")
    if action == "reset_password":
        pw = temp_password()
        u.set_password(pw)
        u.save()
        prof.must_change_password = True
        prof.save(update_fields=["must_change_password"])
        request.session["new_temp_pw"] = {"email": u.email, "password": pw, "user_id": u.id, "reset": True}
        return redirect("manage_employee_created")
    if action == "deactivate" and u.id != request.user.id:
        u.is_active = False
        u.save(update_fields=["is_active"])
        messages.info(request, "Account deactivated. Their records are kept.")
    elif action == "activate":
        u.is_active = True
        u.save(update_fields=["is_active"])
        messages.success(request, "Account reactivated.")
    elif action == "assign":
        program = get_object_or_404(Program, id=request.POST.get("program"))
        due = request.POST.get("due_date") or None
        assign_program(u, program, by=request.user, due_date=date.fromisoformat(due) if due else None)
        messages.success(request, f"Assigned {program.title}.")
    elif action == "unassign":
        pa = get_object_or_404(ProgramAssignment, id=request.POST.get("pa"), user=u)
        pa.is_active = False
        pa.save(update_fields=["is_active"])
        messages.info(request, f"Removed {pa.program.title}. Completed results are kept.")
    elif action == "clear":
        ready, _ = golive_status(u)
        if ready or request.POST.get("override"):
            prof.cleared_at, prof.cleared_by = timezone.now(), request.user
            prof.save(update_fields=["cleared_at", "cleared_by"])
            messages.success(request, f"{prof.display_name} is cleared for live production.")
        else:
            messages.error(request, "Go-Live Certification isn't complete yet.")
    elif action == "unclear":
        prof.cleared_at, prof.cleared_by = None, None
        prof.save(update_fields=["cleared_at", "cleared_by"])
    elif action == "retrain":
        e = get_object_or_404(Enrollment, id=request.POST.get("enrollment"), user=u)
        # keep history: completed enrollment stays with its certificate; reset progress for a new cycle
        e.completed_at, e.started_at = None, None
        due = request.POST.get("due_date") or None
        e.due_date = date.fromisoformat(due) if due else None
        e.save()
        e.module_progress.all().delete()
        messages.success(request, f"{e.course.title} reopened for retraining. Past attempts and certificates are kept.")
    return redirect("manage_employee", user_id=u.id)


@staff_required
def assign_bulk(request):
    form = AssignForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        d = form.cleaned_data
        for u in d["users"]:
            Profile.objects.get_or_create(user=u)
            assign_program(u, d["program"], by=request.user, due_date=d["due_date"])
        messages.success(request, f"Assigned {d['program'].title} to {len(d['users'])} employee(s).")
        return redirect("manage_dashboard")
    return render(request, "training/manage/assign.html", {"form": form})


@staff_required
def courses(request):
    programs = []
    for p in Program.objects.all():
        items = []
        for pc in p.program_courses.select_related("course").order_by("order"):
            c = pc.course
            items.append({"c": c, "modules": c.modules.count(), "minutes": round(c.total_video_seconds / 60),
                          "questions": c.questions.count(), "tasks": c.tasks.count(), "scenarios": c.scenarios.count(),
                          "enrolled": c.enrollments.filter(is_active=True).count(),
                          "completed": c.enrollments.filter(completed_at__isnull=False).count()})
        programs.append({"p": p, "items": items})
    return render(request, "training/manage/courses.html", {"programs": programs})


@staff_required
def attempt_detail(request, attempt_id):
    return redirect("attempt_result", attempt_id=attempt_id)


@staff_required
def export_csv(request):
    resp = HttpResponse(content_type="text/csv")
    resp["Content-Disposition"] = f'attachment; filename="training-results_{date.today():%Y-%m-%d}.csv"'
    w = csv.writer(resp)
    w.writerow(["Employee", "Login email", "Team", "Phone", "City", "Course", "Status", "Progress %", "Due date",
                "Started", "Completed", "Best quiz %", "Quiz attempts", "Certificate ID", "Certificate issued",
                "Renewal due", "Cleared for production"])
    for e in Enrollment.objects.filter(course__is_published=True).select_related("user__profile", "course").order_by("user__email", "course__title"):
        p = e.user.profile
        st = enrollment_status(e)
        cert = e.certificates.first()
        w.writerow([p.display_name, e.user.email, TEAM_LABELS.get(p.team, ""), p.phone, p.city, e.course.title, st.label, st.percent,
                    e.due_date or "", timezone.localtime(e.started_at).strftime("%Y-%m-%d %H:%M") if e.started_at else "",
                    timezone.localtime(e.completed_at).strftime("%Y-%m-%d %H:%M") if e.completed_at else "",
                    st.best_quiz if st.best_quiz is not None else "", e.attempts.filter(submitted_at__isnull=False).count(),
                    cert.code if cert else "", timezone.localtime(cert.issued_at).strftime("%Y-%m-%d %H:%M") if cert else "",
                    cert.renewal_due or "" if cert else "",
                    timezone.localtime(p.cleared_at).strftime("%Y-%m-%d") if p.cleared_at else ""])
    return resp
