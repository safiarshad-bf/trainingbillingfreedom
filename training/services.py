"""Progress, completion and readiness rules (kept in one place so every page agrees)."""
import random
from collections import Counter
from dataclasses import dataclass, field
from datetime import date, timedelta, timezone as dt_timezone

from django.db import transaction
from django.utils import timezone

from .models import (Attempt, Certificate, Course, Enrollment, ModuleProgress, Program, ProgramAssignment,
                     ShadowLog, TaskCompletion, MockCallEvaluation)


# ----------------------------------------------------------------------------- enrollments
def sync_enrollments(user):
    """Make sure the user has an enrollment for every published course in every program assigned to them."""
    for pa in ProgramAssignment.objects.filter(user=user, is_active=True).select_related("program"):
        for course in pa.program.published_courses():
            enr, created = Enrollment.objects.get_or_create(user=user, course=course, defaults={"due_date": pa.due_date})
            if not created and not enr.is_active:
                enr.is_active = True
                enr.save(update_fields=["is_active"])
            if enr.due_date is None and pa.due_date:
                enr.due_date = pa.due_date
                enr.save(update_fields=["due_date"])


def assign_program(user, program, by=None, due_date=None):
    pa, created = ProgramAssignment.objects.get_or_create(user=user, program=program, defaults={"assigned_by": by, "due_date": due_date})
    if not created:
        pa.is_active = True
        if due_date:
            pa.due_date = due_date
        pa.save()
    sync_enrollments(user)
    if due_date:
        Enrollment.objects.filter(user=user, course__in=program.published_courses(), completed_at__isnull=True).update(due_date=due_date)
    return pa


# ----------------------------------------------------------------------------- status
@dataclass
class Part:
    key: str
    label: str
    done: int
    total: int
    ok: bool
    detail: str = ""
    pending: int = 0  # items waiting for a supervisor


@dataclass
class Status:
    state: str                 # coming_soon | not_started | in_progress | needs_review | failed | complete
    label: str
    percent: int
    parts: list = field(default_factory=list)
    best_quiz: int = None
    quiz_passed: bool = False
    overdue: bool = False
    pending_review: int = 0

    @property
    def chip(self):
        return {"complete": "good", "failed": "bad", "needs_review": "warn", "in_progress": "info",
                "not_started": "muted", "coming_soon": "muted"}.get(self.state, "muted")


def enrollment_status(enr: Enrollment) -> Status:
    course = enr.course
    if not course.is_published:
        return Status("coming_soon", "Coming soon", 0)
    parts = []
    modules = list(course.modules.all())
    if modules:
        done = ModuleProgress.objects.filter(enrollment=enr, completed_at__isnull=False).count()
        parts.append(Part("video", "Videos watched", done, len(modules), done >= len(modules)))
    best = None
    passed = False
    attempts_made = 0
    if course.has_quiz:
        subs = list(enr.attempts.filter(submitted_at__isnull=False).values_list("percent", "passed"))
        attempts_made = len(subs)
        if subs:
            best = max(p for p, _ in subs)
            passed = any(ok for _, ok in subs)
        parts.append(Part("quiz", "Quiz", 1 if passed else 0, 1, passed,
                          detail=(f"best {best}%" if best is not None else f"pass mark {course.pass_percent}%")))
    tasks = list(course.tasks.all())
    if tasks:
        comps = {tc.task_id: tc for tc in TaskCompletion.objects.filter(enrollment=enr)}
        signed = sum(1 for t in tasks if comps.get(t.id) and comps[t.id].signed_off_at)
        pending = sum(1 for t in tasks if comps.get(t.id) and comps[t.id].employee_done_at and not comps[t.id].signed_off_at)
        parts.append(Part("tasks", "Hands-on tasks signed off", signed, len(tasks), signed >= len(tasks), pending=pending))
    scenarios = list(course.scenarios.all())
    if scenarios:
        latest = {}
        for ev in MockCallEvaluation.objects.filter(enrollment=enr).order_by("created_at"):
            latest[ev.scenario_id] = ev
        ok = sum(1 for s in scenarios if latest.get(s.id) and latest[s.id].passed)
        parts.append(Part("mock", "Mock calls passed", ok, len(scenarios), ok >= len(scenarios)))
    if course.has_shadowing:
        logs = list(ShadowLog.objects.filter(enrollment=enr))
        sh = sum(1 for l in logs if l.phase == "shadow" and l.confirmed_at)
        rv = sum(1 for l in logs if l.phase == "reverse" and l.confirmed_at)
        pend = sum(1 for l in logs if not l.confirmed_at)
        need_s, need_r = course.min_shadow_days, course.min_reverse_shadow_days
        parts.append(Part("shadow", "Shadowing days confirmed", min(sh, need_s) + min(rv, need_r), need_s + need_r,
                          sh >= need_s and rv >= need_r, detail=f"shadow {sh}/{need_s} · reverse {rv}/{need_r}", pending=pend))

    total_units = sum(p.total for p in parts) or 1
    pct = round(100 * sum(min(p.done, p.total) for p in parts) / total_units) if parts else 0
    pending_review = sum(p.pending for p in parts)
    # once completed, a course stays complete (e.g. if a video is added to it later); retraining clears completed_at
    complete = (bool(parts) and all(p.ok for p in parts)) or bool(enr.completed_at)
    overdue = bool(enr.due_date and enr.due_date < date.today() and not complete)
    if complete:
        st = Status("complete", "Complete", 100, parts)
    elif course.has_quiz and attempts_made and not passed and all(p.ok for p in parts if p.key != "quiz"):
        st = Status("failed", "Not passed — retake", pct, parts)
    elif pending_review:
        st = Status("needs_review", "Waiting for sign-off", pct, parts)
    elif pct > 0 or enr.started_at:
        st = Status("in_progress", "In progress", pct, parts)
    else:
        st = Status("not_started", "Not started", 0, parts)
    st.best_quiz, st.quiz_passed, st.overdue, st.pending_review = best, passed, overdue, pending_review
    return st


def videos_done(enr):
    mods = enr.course.modules.count()
    if not mods or not enr.course.require_full_watch:
        return True
    return ModuleProgress.objects.filter(enrollment=enr, completed_at__isnull=False).count() >= mods


@transaction.atomic
def refresh_completion(enr: Enrollment, attempt: Attempt = None):
    """Set completed_at and issue a certificate when a course becomes complete."""
    st = enrollment_status(enr)
    if st.state == "complete" and not enr.completed_at:
        enr.completed_at = timezone.now()
        enr.save(update_fields=["completed_at"])
        if enr.course.certificate_enabled:
            issue_certificate(enr, attempt)
    return st


def issue_certificate(enr, attempt=None):
    if attempt is None:
        attempt = enr.attempts.filter(passed=True).order_by("-percent", "-submitted_at").first()
    if attempt and hasattr(attempt, "certificate"):
        try:
            return attempt.certificate
        except Certificate.DoesNotExist:
            pass
    when = (attempt.submitted_at if attempt and attempt.submitted_at else timezone.now())
    # dates on the certificate follow the employee's own clock (the offset reported by their browser)
    if attempt and attempt.utc_offset_minutes is not None:
        local = when.astimezone(dt_timezone(timedelta(minutes=attempt.utc_offset_minutes)))
    else:
        local = timezone.localtime(when)
    renewal = None
    if enr.course.renewal_months:
        m = local.month - 1 + enr.course.renewal_months
        y = local.year + m // 12
        renewal = date(y, m % 12 + 1, min(local.day, 28))
    p = enr.user.profile
    return Certificate.objects.create(
        enrollment=enr, attempt=attempt, code=Certificate.new_code(local), issued_at=when,
        employee_name=p.display_name, team_label=p.get_team_display() if p.team else "",
        course_title=enr.course.title,
        score_text=(f"{attempt.score} / {attempt.total} ({attempt.percent}%)" if attempt else "Completed"),
        tz_name=(attempt.tz_name if attempt else ""), utc_offset_minutes=(attempt.utc_offset_minutes if attempt else None),
        renewal_due=renewal)


# ----------------------------------------------------------------------------- quiz
RETAKE_NEW_SHARE = 0.35      # on a retake, about this share of the questions are ones not in the last attempt


def pick_questions(enr: Enrollment):
    """Questions for a new attempt.

    First attempt: a random set of `quiz_size` from the pool (so trainees don't all get the same test).
    Retake: about 35% are questions that weren't in the last attempt (never-seen ones first); the rest come from
    the last attempt, always including safety-critical questions the trainee got wrong.
    """
    pool = list(enr.course.questions.prefetch_related("choices"))
    n = enr.course.quiz_size if 0 < enr.course.quiz_size < len(pool) else len(pool)
    last = enr.attempts.filter(submitted_at__isnull=False).order_by("-started_at").first()
    if n == len(pool) or not last:
        return random.sample(pool, n)
    last_ids = set(last.question_order)
    seen = Counter(qid for a in enr.attempts.filter(submitted_at__isnull=False) for qid in a.question_order)
    fresh = [q for q in pool if q.id not in last_ids]
    random.shuffle(fresh)
    fresh.sort(key=lambda q: seen[q.id])                      # never-seen first
    repeat = [q for q in pool if q.id in last_ids]
    missed_critical = [q for q in repeat if q.critical and not _answered_right(last, q)]
    others = [q for q in repeat if q not in missed_critical]
    random.shuffle(others)
    k_new = min(len(fresh), max(1, round(n * RETAKE_NEW_SHARE)), n - len(missed_critical))
    chosen = missed_critical[:n] + fresh[:k_new]
    chosen += others[:n - len(chosen)]
    chosen += fresh[k_new:k_new + n - len(chosen)]            # small pools: top up with more new ones
    return chosen


def _answered_right(attempt, q):
    picked = (attempt.answers or {}).get(str(q.id))
    if isinstance(picked, dict):
        picked = picked.get("choice")
    return any(c.id == picked and c.is_correct for c in q.choices.all())


def start_attempt(enr: Enrollment) -> Attempt:
    open_attempt = enr.attempts.filter(submitted_at__isnull=True).first()
    if open_attempt:
        return open_attempt
    qs = pick_questions(enr)
    random.shuffle(qs)
    order = [q.id for q in qs]
    choice_order = {}
    for q in qs:
        ids = [c.id for c in q.choices.all()]
        random.shuffle(ids)
        choice_order[str(q.id)] = ids
    if not enr.started_at:
        enr.started_at = timezone.now()
        enr.save(update_fields=["started_at"])
    return Attempt.objects.create(enrollment=enr, number=enr.attempts.count() + 1, question_order=order,
                                  choice_order=choice_order, total=len(order))


# ----------------------------------------------------------------------------- go-live readiness
def golive_status(user):
    """(ready, items) for the Go-Live Certification program(s)."""
    items = []
    for prog in Program.objects.filter(kind="certification"):
        for course in prog.published_courses():
            enr = Enrollment.objects.filter(user=user, course=course).first()
            st = enrollment_status(enr) if enr else Status("not_started", "Not assigned", 0)
            items.append((course, enr, st))
    ready = bool(items) and all(st.state == "complete" for _, _, st in items)
    return ready, items


def program_progress(user, program):
    courses = program.published_courses()
    if not courses:
        return 0, 0, 0
    enrs = {e.course_id: e for e in Enrollment.objects.filter(user=user, course__in=courses)}
    done = sum(1 for c in courses if c.id in enrs and enrs[c.id].completed_at)
    return done, len(courses), round(100 * done / len(courses))
