"""Data model for the BillingFreedom® Academy.

Programs group courses by level (1 VMA Core, 2 the client's EHR system, 3 role tracks, then Go-Live Certification). A course can contain any
mix of components: video modules, a graded quiz, hands-on tasks signed off by a supervisor,
mock-call scenarios graded on a rubric, and a shadowing log. A course is complete when every
component it contains is complete.
"""
import secrets
from django.conf import settings
from django.db import models
from django.utils import timezone

User = settings.AUTH_USER_MODEL

TEAMS = [
    ("vma_front", "VMA · Front-Desk & Scheduling"),
    ("vma_ins", "VMA · Insurance & Prior Auth"),
    ("vma_billing", "VMA · Billing & Back-Office"),
    ("vma_clinical", "VMA · Clinical Support & Scribing"),
    ("billing", "Medical Billing & Coding"),
    ("ar", "AR & Denials"),
    ("credentialing", "Credentialing"),
    ("qa", "Quality & Compliance"),
    ("management", "Management"),
    ("other", "Other"),
]


class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="profile")
    full_name = models.CharField(max_length=120, blank=True)
    phone = models.CharField(max_length=40, blank=True)
    address = models.CharField("Street address", max_length=200, blank=True)
    city = models.CharField(max_length=80, blank=True)
    country = models.CharField(max_length=80, blank=True, default="Pakistan")
    personal_email = models.EmailField(blank=True)
    team = models.CharField(max_length=30, choices=TEAMS, blank=True)
    is_evaluator = models.BooleanField(default=False, help_text="QA lead / senior VMA who grades mock calls and signs off tasks and shadowing.")
    supervisor = models.ForeignKey(User, null=True, blank=True, on_delete=models.SET_NULL, related_name="trainees",
                                   help_text="Evaluator responsible for this employee's sign-offs.")
    must_change_password = models.BooleanField(default=True)
    profile_completed_at = models.DateTimeField(null=True, blank=True)
    agreement_accepted_at = models.DateTimeField("Confidentiality agreement accepted", null=True, blank=True)
    agreement_signed_name = models.CharField(max_length=120, blank=True)
    agreement_ip = models.GenericIPAddressField(null=True, blank=True)
    cleared_at = models.DateTimeField("Cleared for live production", null=True, blank=True)
    cleared_by = models.ForeignKey(User, null=True, blank=True, on_delete=models.SET_NULL, related_name="+")
    admin_notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.display_name

    @property
    def display_name(self):
        return self.full_name or self.user.email

    @property
    def profile_complete(self):
        return bool(self.profile_completed_at and self.full_name and self.phone and self.address and self.city)


class Category(models.Model):
    """A system a video shows (eClinicalWorks, athenaOne, Availity…). Used to filter the video library."""
    slug = models.SlugField(unique=True)
    name = models.CharField(max_length=60)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order", "name"]
        verbose_name_plural = "categories"

    def __str__(self):
        return self.name


class Program(models.Model):
    KINDS = [("core", "Core curriculum"), ("system", "EHR system"), ("track", "Role track"), ("certification", "Go-Live certification")]
    slug = models.SlugField(unique=True)
    title = models.CharField(max_length=120)
    kind = models.CharField(max_length=20, choices=KINDS, default="core")
    level = models.PositiveSmallIntegerField(null=True, blank=True, help_text="1 = everyone, 2 = the client's EHR system, 3 = role track. Empty for Go-Live.")
    description = models.TextField(blank=True)
    order = models.PositiveIntegerField(default=0)
    courses = models.ManyToManyField("Course", through="ProgramCourse", related_name="programs")

    class Meta:
        ordering = ["order", "title"]

    def __str__(self):
        return f"Level {self.level} · {self.title}" if self.level else self.title

    @property
    def label(self):
        """Kicker shown above the program title, e.g. 'Level 2 · EHR system'."""
        kind = self.get_kind_display()
        return f"Level {self.level} · {kind}" if self.level else ("Final step · " + kind if self.kind == "certification" else kind)

    def published_courses(self):
        return [pc.course for pc in self.program_courses.select_related("course").order_by("order") if pc.course.is_published]


class Course(models.Model):
    slug = models.SlugField(unique=True)
    title = models.CharField(max_length=160)
    section = models.CharField(max_length=120, blank=True, help_text="Group heading inside a program, e.g. 'Communication & Patient Experience'.")
    summary = models.CharField(max_length=300, blank=True)
    topics = models.TextField(blank=True, help_text="One topic per line (shown on the course page).")
    is_published = models.BooleanField(default=True, help_text="Unpublished courses show as 'Coming soon'.")
    pass_percent = models.PositiveIntegerField(default=90, help_text="BillingFreedom® Academy pass mark: 90% on every test.")
    certificate_enabled = models.BooleanField(default=False)
    renewal_months = models.PositiveIntegerField(default=0, help_text="0 = no renewal. HIPAA = 12.")
    require_full_watch = models.BooleanField(default=True)
    min_shadow_days = models.PositiveIntegerField(default=0)
    min_reverse_shadow_days = models.PositiveIntegerField(default=0)
    mock_pass_percent = models.PositiveIntegerField(default=90)
    quiz_size = models.PositiveIntegerField(default=0, help_text="Questions per test attempt, drawn from this course's question pool. "
                                            "0 = every question. On a retake about a third are swapped for questions not in the last attempt.")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["title"]

    def __str__(self):
        return self.title

    @property
    def topic_list(self):
        return [t.strip() for t in self.topics.splitlines() if t.strip()]

    @property
    def has_modules(self):
        return self.modules.exists()

    @property
    def has_quiz(self):
        return self.questions.exists()

    @property
    def quiz_length(self):
        """How many questions one attempt has."""
        pool = self.questions.count()
        return min(self.quiz_size, pool) if self.quiz_size else pool

    @property
    def has_tasks(self):
        return self.tasks.exists()

    @property
    def has_mock_calls(self):
        return self.scenarios.exists()

    @property
    def has_shadowing(self):
        return self.min_shadow_days > 0 or self.min_reverse_shadow_days > 0

    @property
    def total_video_seconds(self):
        return sum(m.duration_seconds for m in self.modules.all())

    @property
    def category_list(self):
        """The systems this course's videos show, in category order."""
        return list(Category.objects.filter(modules__course=self).distinct().order_by("order", "name"))


class ProgramCourse(models.Model):
    program = models.ForeignKey(Program, on_delete=models.CASCADE, related_name="program_courses")
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name="program_links")
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order"]
        unique_together = [("program", "course")]


class Module(models.Model):
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name="modules")
    order = models.PositiveIntegerField(default=1)
    title = models.CharField(max_length=160)
    summary = models.CharField(max_length=300, blank=True)
    video_path = models.CharField(max_length=300, blank=True, help_text="Path inside the app's private protected/ folder, e.g. videos/hipaa-m1.mp4")
    video_file = models.FileField(upload_to="videos/", blank=True, help_text="Or upload a video (MP4). Uploads are private: only enrolled employees can play them.")
    poster_path = models.CharField(max_length=300, blank=True, help_text="Cover image in protected/, e.g. videos/hipaa-m1.jpg")
    duration_seconds = models.FloatField(default=0, help_text="Video length in seconds (used for watch tracking).")
    notes_html = models.TextField(blank=True, help_text="Module notes shown under the video (HTML allowed).")
    categories = models.ManyToManyField(Category, blank=True, related_name="modules",
                                        help_text="Systems shown in this video (eClinicalWorks, athenaOne…). Used by the video library filters.")

    class Meta:
        ordering = ["course", "order"]

    def __str__(self):
        return f"{self.course.title} · {self.order}. {self.title}"

    @property
    def minutes(self):
        return max(1, round(self.duration_seconds / 60)) if self.duration_seconds else 0


class Question(models.Model):
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name="questions")
    order = models.PositiveIntegerField(default=1)
    topic = models.CharField(max_length=120, blank=True)
    text = models.TextField()
    explanation = models.TextField(blank=True)
    critical = models.BooleanField("Safety-critical", default=False,
                                   help_text="If missed, it is asked again on the next attempt.")
    ref = models.CharField("Bank ID", max_length=20, blank=True, help_text="ID in the question bank, e.g. VMA-031.")

    class Meta:
        ordering = ["course", "order"]

    def __str__(self):
        return self.text[:80]


class Choice(models.Model):
    question = models.ForeignKey(Question, on_delete=models.CASCADE, related_name="choices")
    order = models.PositiveIntegerField(default=1)
    text = models.CharField(max_length=400)
    is_correct = models.BooleanField(default=False)

    class Meta:
        ordering = ["question", "order"]

    def __str__(self):
        return self.text


class PracticalTask(models.Model):
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name="tasks")
    order = models.PositiveIntegerField(default=1)
    title = models.CharField(max_length=200)
    instructions = models.TextField(blank=True)

    class Meta:
        ordering = ["course", "order"]

    def __str__(self):
        return self.title


class Scenario(models.Model):
    """A mock-call scenario graded on the course's rubric."""
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name="scenarios")
    order = models.PositiveIntegerField(default=1)
    title = models.CharField(max_length=160)
    brief = models.TextField(blank=True)

    class Meta:
        ordering = ["course", "order"]

    def __str__(self):
        return self.title


class RubricCriterion(models.Model):
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name="criteria")
    order = models.PositiveIntegerField(default=1)
    title = models.CharField(max_length=120)
    description = models.CharField(max_length=300, blank=True)
    max_points = models.PositiveIntegerField(default=5)

    class Meta:
        ordering = ["course", "order"]

    def __str__(self):
        return self.title


class ProgramAssignment(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="program_assignments")
    program = models.ForeignKey(Program, on_delete=models.CASCADE, related_name="assignments")
    assigned_at = models.DateTimeField(auto_now_add=True)
    assigned_by = models.ForeignKey(User, null=True, blank=True, on_delete=models.SET_NULL, related_name="+")
    due_date = models.DateField(null=True, blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        unique_together = [("user", "program")]


class Enrollment(models.Model):
    """One employee's progress through one course."""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="enrollments")
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name="enrollments")
    created_at = models.DateTimeField(auto_now_add=True)
    due_date = models.DateField(null=True, blank=True)
    started_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    shadow_signed_off_by = models.ForeignKey(User, null=True, blank=True, on_delete=models.SET_NULL, related_name="+")
    is_active = models.BooleanField(default=True)

    class Meta:
        unique_together = [("user", "course")]

    def __str__(self):
        return f"{self.user} · {self.course}"


class ModuleProgress(models.Model):
    enrollment = models.ForeignKey(Enrollment, on_delete=models.CASCADE, related_name="module_progress")
    module = models.ForeignKey(Module, on_delete=models.CASCADE)
    max_position = models.FloatField(default=0)
    completed_at = models.DateTimeField(null=True, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = [("enrollment", "module")]


class Attempt(models.Model):
    enrollment = models.ForeignKey(Enrollment, on_delete=models.CASCADE, related_name="attempts")
    number = models.PositiveIntegerField(default=1)
    started_at = models.DateTimeField(auto_now_add=True)
    submitted_at = models.DateTimeField(null=True, blank=True)
    question_order = models.JSONField(default=list)
    choice_order = models.JSONField(default=dict)
    answers = models.JSONField(default=dict)
    score = models.PositiveIntegerField(null=True, blank=True)
    total = models.PositiveIntegerField(default=0)
    percent = models.PositiveIntegerField(null=True, blank=True)
    passed = models.BooleanField(null=True)
    tz_name = models.CharField(max_length=64, blank=True)
    utc_offset_minutes = models.IntegerField(null=True, blank=True)

    class Meta:
        ordering = ["-started_at"]


class Certificate(models.Model):
    enrollment = models.ForeignKey(Enrollment, on_delete=models.CASCADE, related_name="certificates")
    attempt = models.OneToOneField(Attempt, null=True, blank=True, on_delete=models.SET_NULL)
    code = models.CharField(max_length=40, unique=True)
    issued_at = models.DateTimeField(default=timezone.now)
    employee_name = models.CharField(max_length=120)
    team_label = models.CharField(max_length=120, blank=True)
    course_title = models.CharField(max_length=160)
    score_text = models.CharField(max_length=60, blank=True)
    tz_name = models.CharField(max_length=64, blank=True)
    utc_offset_minutes = models.IntegerField(null=True, blank=True)
    renewal_due = models.DateField(null=True, blank=True)

    class Meta:
        ordering = ["-issued_at"]

    @staticmethod
    def new_code(when=None):
        when = when or timezone.now()
        alphabet = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"
        return f"BF-{when:%Y%m%d}-" + "".join(secrets.choice(alphabet) for _ in range(6))


class TaskCompletion(models.Model):
    enrollment = models.ForeignKey(Enrollment, on_delete=models.CASCADE, related_name="task_completions")
    task = models.ForeignKey(PracticalTask, on_delete=models.CASCADE)
    employee_done_at = models.DateTimeField(null=True, blank=True)
    employee_note = models.TextField(blank=True)
    signed_off_by = models.ForeignKey(User, null=True, blank=True, on_delete=models.SET_NULL, related_name="+")
    signed_off_at = models.DateTimeField(null=True, blank=True)
    reviewer_note = models.TextField(blank=True)

    class Meta:
        unique_together = [("enrollment", "task")]


class MockCallEvaluation(models.Model):
    enrollment = models.ForeignKey(Enrollment, on_delete=models.CASCADE, related_name="mock_evaluations")
    scenario = models.ForeignKey(Scenario, on_delete=models.CASCADE)
    evaluator = models.ForeignKey(User, null=True, on_delete=models.SET_NULL, related_name="+")
    scores = models.JSONField(default=dict)
    total = models.PositiveIntegerField(default=0)
    max_total = models.PositiveIntegerField(default=0)
    percent = models.PositiveIntegerField(default=0)
    passed = models.BooleanField(default=False)
    comments = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]


class ShadowLog(models.Model):
    PHASES = [("shadow", "Shadowing (listening to a senior VMA)"), ("reverse", "Reverse-shadowing (handling calls, QA monitoring)")]
    enrollment = models.ForeignKey(Enrollment, on_delete=models.CASCADE, related_name="shadow_logs")
    date = models.DateField()
    phase = models.CharField(max_length=10, choices=PHASES)
    hours = models.DecimalField(max_digits=4, decimal_places=1, default=8)
    mentor_name = models.CharField("Senior VMA / QA lead", max_length=120, blank=True)
    notes = models.TextField(blank=True)
    confirmed_by = models.ForeignKey(User, null=True, blank=True, on_delete=models.SET_NULL, related_name="+")
    confirmed_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["date"]
        unique_together = [("enrollment", "date", "phase")]
