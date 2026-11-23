"""Load (or update) the BillingFreedom® curriculum. Safe to re-run: matches by slug/order and keeps all progress."""
from django.core.management.base import BaseCommand
from django.db import transaction

from training.models import (Category, Choice, Course, Module, PracticalTask, Program, ProgramCourse, Question, RubricCriterion,
                             Scenario)

from .content.curriculum import CATEGORIES, COURSES, PROGRAMS

COURSE_FIELDS = ["title", "section", "summary", "is_published", "pass_percent", "certificate_enabled", "renewal_months",
                 "min_shadow_days", "min_reverse_shadow_days", "mock_pass_percent", "quiz_size"]
DEFAULTS = dict(section="", summary="", is_published=True, pass_percent=90, certificate_enabled=False, renewal_months=0,
                min_shadow_days=0, min_reverse_shadow_days=0, mock_pass_percent=90, quiz_size=0)


def _sync(model, parent_field, parent, rows, build, has_history=False):
    """Upsert rows by (parent, order); drop extras unless learners already have history on them."""
    kept = []
    for i, row in enumerate(rows, 1):
        obj, _ = model.objects.update_or_create(**{parent_field: parent, "order": i}, defaults=build(row))
        kept.append(obj)
    extras = model.objects.filter(**{parent_field: parent, "order__gt": len(rows)})
    if not has_history:
        extras.delete()
    return kept


class Command(BaseCommand):
    help = "Load the BillingFreedom VMA curriculum (programs, courses, videos, quizzes, tasks, mock-call rubric)."

    def add_arguments(self, parser):
        parser.add_argument("--keep-published", action="store_true",
                            help="Don't change is_published on existing courses (keeps changes made in the content admin).")

    @transaction.atomic
    def handle(self, *args, **opts):
        n = {"courses": 0, "modules": 0, "questions": 0, "tasks": 0, "scenarios": 0}
        cats = {}
        for i, (cslug, cname) in enumerate(CATEGORIES, 1):
            cats[cslug], _ = Category.objects.update_or_create(slug=cslug, defaults={"name": cname, "order": i})
        for slug, c in COURSES.items():
            data = {k: c.get(k, DEFAULTS.get(k)) for k in COURSE_FIELDS}
            data["topics"] = "\n".join(c.get("topics", []))
            existing = Course.objects.filter(slug=slug).first()
            if existing and opts["keep_published"]:
                data.pop("is_published")
            course, _ = Course.objects.update_or_create(slug=slug, defaults=data)
            history = course.enrollments.exists()
            n["courses"] += 1

            mods = _sync(Module, "course", course, c.get("modules", []), lambda m: dict(
                title=m["title"], summary=m.get("summary", ""), video_path=m.get("video", ""), poster_path=m.get("poster", ""),
                duration_seconds=m.get("duration", 0), notes_html=m.get("notes", "").strip()), history)
            for mobj, m in zip(mods, c.get("modules", [])):
                mobj.categories.set([cats[x] for x in m.get("cats", [])])
            n["modules"] += len(mods)

            qrows = c.get("questions", [])
            qs = _sync(Question, "course", course, qrows, lambda x: dict(
                topic=x["topic"], text=x["text"], explanation=x["explanation"], critical=x.get("critical", False), ref=x.get("ref", "")),
                course.enrollments.filter(attempts__isnull=False).exists())
            for qobj, x in zip(qs, qrows):
                _sync(Choice, "question", qobj, list(enumerate(x["options"])), lambda o, x=x: dict(
                    text=o[1], is_correct=(o[0] == x["correct"])))
            n["questions"] += len(qs)

            n["tasks"] += len(_sync(PracticalTask, "course", course, c.get("tasks", []),
                                    lambda t: dict(title=t[0], instructions=t[1]), history))
            n["scenarios"] += len(_sync(Scenario, "course", course, c.get("scenarios", []),
                                        lambda s: dict(title=s[0], brief=s[1]), history))
            _sync(RubricCriterion, "course", course, c.get("criteria", []),
                  lambda r: dict(title=r[0], description=r[1], max_points=5), history)

        for p in PROGRAMS:
            prog, _ = Program.objects.update_or_create(slug=p["slug"], defaults=dict(
                title=p["title"], kind=p["kind"], level=p.get("level"), order=p["order"], description=p["description"]))
            wanted = []
            for i, slug in enumerate(p["courses"], 1):
                course = Course.objects.get(slug=slug)
                ProgramCourse.objects.update_or_create(program=prog, course=course, defaults={"order": i})
                wanted.append(course.id)
            ProgramCourse.objects.filter(program=prog).exclude(course_id__in=wanted).delete()

        live = Course.objects.filter(is_published=True).count()
        self.stdout.write(self.style.SUCCESS(
            f"Curriculum loaded: {len(PROGRAMS)} programs, {len(CATEGORIES)} system categories, {n['courses']} courses ({live} live, {n['courses'] - live} coming soon), "
            f"{n['modules']} videos, {n['questions']} quiz questions, {n['tasks']} hands-on tasks, {n['scenarios']} mock-call scenarios."))
