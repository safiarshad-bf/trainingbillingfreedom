import json

from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.test import TestCase, override_settings
from django.urls import reverse

from .models import Choice, Course, Enrollment, ModuleProgress, Profile, Program
from .services import assign_program, enrollment_status, golive_status

User = get_user_model()


@override_settings(SECURE_SSL_REDIRECT=False)
class PortalTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("createcachetable", verbosity=0)
        call_command("seed_trainings", verbosity=0)
        cls.user = User.objects.create_user(username="a@bf.com", email="a@bf.com", password="Pass-word-123")
        Profile.objects.create(user=cls.user, full_name="Ayesha Khan", phone="1", address="x", city="y",
                               must_change_password=False, profile_completed_at="2026-11-01T00:00Z",
                               agreement_accepted_at="2026-11-01T00:00Z")
        for slug in ("vma-core", "golive"):
            assign_program(cls.user, Program.objects.get(slug=slug))

    def setUp(self):
        self.client.login(email="a@bf.com", password="Pass-word-123")

    def test_onboarding_redirects_new_user(self):
        u = User.objects.create_user(username="n@bf.com", email="n@bf.com", password="Temp-pass-123")
        Profile.objects.create(user=u)
        self.client.login(email="n@bf.com", password="Temp-pass-123")
        self.assertRedirects(self.client.get("/"), "/password/")

    def test_progress_cannot_skip(self):
        mod = Course.objects.get(slug="hipaa-privacy-security").modules.first()
        r = self.client.post("/api/progress/", json.dumps({"module_id": mod.id, "position": 9999}), content_type="application/json")
        self.assertLessEqual(r.json()["max_position"], 91)
        self.assertFalse(r.json()["completed"])

    def test_quiz_pass_issues_certificate(self):
        enr = Enrollment.objects.get(user=self.user, course__slug="hipaa-privacy-security")
        for m in enr.course.modules.all():
            ModuleProgress.objects.create(enrollment=enr, module=m, max_position=m.duration_seconds, completed_at="2026-11-01T00:00Z")
        r = self.client.post("/course/hipaa-privacy-security/quiz/start/")
        att_id = int(r.url.strip("/").split("/")[-1])
        state = self.client.get(f"/api/attempt/{att_id}/").json()
        self.assertNotIn("correct", state["questions"][0])           # answers are not leaked before answering
        for q in state["questions"]:
            cid = Choice.objects.get(question_id=q["id"], is_correct=True).id
            self.client.post(f"/api/attempt/{att_id}/answer/", json.dumps({"question_id": q["id"], "choice_id": cid}), content_type="application/json")
        r = self.client.post(f"/api/attempt/{att_id}/finish/", json.dumps({"tz": "Asia/Karachi", "offset": 300}), content_type="application/json")
        self.assertIn("redirect", r.json())
        enr.refresh_from_db()
        self.assertIsNotNone(enr.completed_at)
        cert = enr.certificates.get()
        pdf = self.client.get(f"/certificate/{cert.code}.pdf")
        self.assertEqual(pdf["Content-Type"], "application/pdf")

    def test_gate_needs_every_part(self):
        ready, items = golive_status(self.user)
        self.assertFalse(ready)
        self.assertEqual(len(items), 4)   # HIPAA, live mock calls, mock call audit, shadowing

    def test_employee_cannot_open_admin(self):
        self.assertEqual(self.client.get("/manage/").status_code, 403)

    def test_coming_soon_course_status(self):
        enr = Enrollment(user=self.user, course=Course.objects.get(slug="core-triage-escalation"))
        self.assertEqual(enrollment_status(enr).state, "coming_soon")

    def test_insurance_courses_render_and_pass(self):
        for slug in ("core-providers-payers", "core-insurance-basics", "core-plan-types"):
            enr = Enrollment.objects.get(user=self.user, course__slug=slug)
            self.assertEqual(self.client.get(f"/course/{slug}/").status_code, 200)
            for m in enr.course.modules.all():
                self.assertGreater(m.duration_seconds, 60, m.title)
                self.assertEqual(self.client.get(f"/course/{slug}/video/{m.order}/").status_code, 200)
                ModuleProgress.objects.create(enrollment=enr, module=m, max_position=m.duration_seconds, completed_at="2026-11-01T00:00Z")
            r = self.client.post(f"/course/{slug}/quiz/start/")
            att_id = int(r.url.strip("/").split("/")[-1])
            for q in self.client.get(f"/api/attempt/{att_id}/").json()["questions"]:
                self.assertEqual(Choice.objects.filter(question_id=q["id"], is_correct=True).count(), 1)
                cid = Choice.objects.get(question_id=q["id"], is_correct=True).id
                self.client.post(f"/api/attempt/{att_id}/answer/", json.dumps({"question_id": q["id"], "choice_id": cid}), content_type="application/json")
            self.client.post(f"/api/attempt/{att_id}/finish/", "{}", content_type="application/json")
            enr.refresh_from_db()
            self.assertIsNotNone(enr.completed_at, slug)

    # ------------------------------------------------------------------ content protection
    def _video_page(self):
        mod = Course.objects.get(slug="hipaa-privacy-security").modules.first()
        html = self.client.get(f"/course/hipaa-privacy-security/video/{mod.order}/").content.decode()
        return mod, html

    def test_video_page_uses_private_links_and_watermark(self):
        mod, html = self._video_page()
        self.assertNotIn("/static/training/videos", html)
        self.assertIn(f"/stream/{mod.id}/video/?t=", html)
        self.assertIn('id="wm"', html)
        self.assertIn("a@bf.com", html)                          # name/email watermark
        self.assertIn("protect.js", html)

    def test_stream_only_for_its_owner(self):
        import re
        mod, html = self._video_page()
        url = re.search(r'src="(/stream/[^"]+)"', html).group(1).replace("&amp;", "&")
        r = self.client.get(url, HTTP_RANGE="bytes=0-99", HTTP_SEC_FETCH_DEST="video")
        self.assertEqual(r.status_code, 206)
        self.assertEqual(len(b"".join(r.streaming_content)), 100)
        self.assertEqual(r["Cache-Control"], "private, no-store")
        # opened directly in a browser tab (to save it): refused
        self.assertEqual(self.client.get(url, HTTP_SEC_FETCH_DEST="document").status_code, 403)
        # no token / tampered token: refused
        self.assertEqual(self.client.get(f"/stream/{mod.id}/video/").status_code, 403)
        self.assertEqual(self.client.get(url[:-3] + "xyz").status_code, 403)
        # another employee can't use this link
        other = User.objects.create_user(username="b@bf.com", email="b@bf.com", password="Pass-word-123")
        Profile.objects.create(user=other, full_name="Bilal Ahmed", phone="1", address="x", city="y", must_change_password=False,
                               profile_completed_at="2026-11-01T00:00Z", agreement_accepted_at="2026-11-01T00:00Z")
        assign_program(other, Program.objects.get(slug="vma-core"))
        self.client.logout()
        self.client.login(email="b@bf.com", password="Pass-word-123")
        self.assertEqual(self.client.get(url, HTTP_SEC_FETCH_DEST="video").status_code, 403)
        # signed out: sent to login
        self.client.logout()
        self.assertEqual(self.client.get(url).status_code, 302)

    @override_settings(VIDEO_X_ACCEL=True)
    def test_stream_hands_off_to_nginx_in_production(self):
        import re
        mod, html = self._video_page()
        url = re.search(r'src="(/stream/[^"]+)"', html).group(1).replace("&amp;", "&")
        r = self.client.get(url, HTTP_SEC_FETCH_DEST="video")
        self.assertEqual(r["X-Accel-Redirect"], "/_protected/app/" + mod.video_path)

    def test_agreement_required_once(self):
        u = User.objects.create_user(username="c@bf.com", email="c@bf.com", password="Pass-word-123")
        Profile.objects.create(user=u, full_name="Hamza Raza", phone="1", address="x", city="y",
                               must_change_password=False, profile_completed_at="2026-11-01T00:00Z")
        self.client.logout()
        self.client.login(email="c@bf.com", password="Pass-word-123")
        self.assertRedirects(self.client.get("/"), "/agreement/")
        r = self.client.post("/agreement/", {"signed_name": "Someone Else", "agree": "on"})
        self.assertEqual(r.status_code, 200)                     # wrong name: not accepted
        self.client.post("/agreement/", {"signed_name": "  hamza   raza ", "agree": "on"})
        u.profile.refresh_from_db()
        self.assertIsNotNone(u.profile.agreement_accepted_at)
        self.assertEqual(u.profile.agreement_ip, "127.0.0.1")
        self.assertEqual(self.client.get("/").status_code, 200)

    @override_settings(TRAINING_ALLOWED_IPS=["203.0.113.0/28"], BEHIND_PROXY=True)
    def test_company_pc_lock(self):
        self.client.logout()
        r = self.client.post("/login/", {"email": "a@bf.com", "password": "Pass-word-123"}, HTTP_X_REAL_IP="198.51.100.7")
        self.assertContains(r, "company computer")
        self.assertNotIn("_auth_user_id", self.client.session)
        r = self.client.post("/login/", {"email": "a@bf.com", "password": "Pass-word-123"}, HTTP_X_REAL_IP="203.0.113.5")
        self.assertEqual(r.status_code, 302)
        self.assertEqual(self.client.get("/", HTTP_X_REAL_IP="203.0.113.5").status_code, 200)
        # same session from outside the office: blocked and signed out
        r = self.client.get("/", HTTP_X_REAL_IP="198.51.100.7")
        self.assertEqual(r.status_code, 403)
        self.assertContains(r, "198.51.100.7", status_code=403)
        self.assertNotIn("_auth_user_id", self.client.session)
        # admins can sign in from anywhere
        User.objects.create_user(username="boss@bf.com", email="boss@bf.com", password="Pass-word-123", is_staff=True)
        r = self.client.post("/login/", {"email": "boss@bf.com", "password": "Pass-word-123"}, HTTP_X_REAL_IP="198.51.100.7")
        self.assertEqual(r.status_code, 302)

    # ------------------------------------------------------------------ question pools and retakes
    def _take(self, slug, right=True):
        r = self.client.post(f"/course/{slug}/quiz/start/")
        att_id = int(r.url.strip("/").split("/")[-1])
        qids = [q["id"] for q in self.client.get(f"/api/attempt/{att_id}/").json()["questions"]]
        for qid in qids:
            cid = Choice.objects.filter(question_id=qid, is_correct=right).first().id
            self.client.post(f"/api/attempt/{att_id}/answer/", json.dumps({"question_id": qid, "choice_id": cid}),
                             content_type="application/json")
        self.client.post(f"/api/attempt/{att_id}/finish/", "{}", content_type="application/json")
        return qids

    def _watch_all(self, slug):
        enr = Enrollment.objects.get(user=self.user, course__slug=slug)
        for m in enr.course.modules.all():
            ModuleProgress.objects.get_or_create(enrollment=enr, module=m, defaults=dict(
                max_position=m.duration_seconds, completed_at="2026-11-01T00:00Z"))
        return enr

    def test_bank_loaded(self):
        from .models import Question
        self.assertEqual(Question.objects.exclude(ref="").count(), 114)          # 120 minus the 6 go-live questions
        self.assertEqual(Course.objects.get(slug="hipaa-privacy-security").questions.count(), 35)
        self.assertTrue(Question.objects.filter(ref="VMA-049", critical=True, course__slug="core-triage-escalation").exists())

    def test_retake_swaps_about_a_third(self):
        slug = "core-plan-types"
        enr = self._watch_all(slug)
        n, pool = enr.course.quiz_size, enr.course.questions.count()
        first = self._take(slug, right=False)
        self.assertEqual(len(first), n)
        self.assertEqual(len(set(first)), n)
        second = self._take(slug, right=False)
        new = len(set(second) - set(first))
        self.assertEqual(len(second), n)
        self.assertTrue(0.3 <= new / n <= 0.4, (new, n))
        third = self._take(slug, right=False)
        self.assertTrue(0.3 <= len(set(third) - set(second)) / n <= 0.4)
        self.assertGreater(len(set(first) | set(second) | set(third)), n + 6)   # the whole pool gets used

    def test_missed_safety_questions_come_back(self):
        from .models import Question
        slug = "hipaa-privacy-security"
        self._watch_all(slug)
        for _ in range(6):                                   # keep failing until some critical questions were missed
            first = self._take(slug, right=False)
            missed = set(Question.objects.filter(id__in=first, critical=True).values_list("id", flat=True))
            if missed:
                break
        self.assertTrue(missed)
        second = self._take(slug, right=True)
        self.assertTrue(missed <= set(second))

    # ------------------------------------------------------------------ Academy: levels, systems, library
    def test_academy_levels(self):
        levels = {p.slug: p.level for p in Program.objects.all()}
        self.assertEqual(levels["vma-core"], 1)
        self.assertEqual((levels["ehr-ecw"], levels["ehr-athena"]), (2, 2))
        self.assertEqual(levels["track-insurance-pa"], 3)
        self.assertIsNone(levels["golive"])
        core = [c.slug for c in Program.objects.get(slug="vma-core").courses.all()]
        self.assertNotIn("core-ecw", core)                      # eCW moved to its own level-2 program
        ecw = [pc.course.slug for pc in Program.objects.get(slug="ehr-ecw").program_courses.order_by("order")]
        self.assertEqual(ecw, ["core-ecw", "ecw-workflows"])
        self.assertEqual(Program.objects.get(slug="ehr-ecw").label, "Level 2 · EHR system")

    def test_new_courses_have_videos_and_pools(self):
        from django.conf import settings
        from pathlib import Path
        expect = {"ecw-workflows": 4, "athena-referrals": 1, "ins-referrals": 3, "ins-prior-auth": 1}
        for slug, n in expect.items():
            c = Course.objects.get(slug=slug)
            self.assertTrue(c.is_published, slug)
            self.assertEqual(c.modules.count(), n, slug)
            self.assertGreaterEqual(c.questions.count(), round(c.quiz_size * 1.5), slug)   # room for retakes to change
            for m in c.modules.all():
                self.assertTrue((Path(settings.PROTECTED_ROOT) / m.video_path).exists(), m.video_path)
                self.assertTrue((Path(settings.PROTECTED_ROOT) / m.poster_path).exists(), m.poster_path)
                for q in c.questions.all():
                    self.assertEqual(q.choices.filter(is_correct=True).count(), 1, q.text)
        cats = lambda slug: {c.slug for m in Course.objects.get(slug=slug).modules.all() for c in m.categories.all()}
        self.assertEqual(cats("ecw-workflows"), {"ecw"})
        self.assertEqual(cats("athena-referrals"), {"athena"})
        self.assertEqual(cats("ins-referrals"), {"availity", "uhc", "ecw"})

    def test_library_filters_by_system(self):
        assign_program(self.user, Program.objects.get(slug="ehr-ecw"))
        r = self.client.get("/library/")
        self.assertEqual(r.status_code, 200)
        html = r.content.decode()
        self.assertIn("Creating a new patient chart", html)       # assigned eCW program
        self.assertIn("HIPAA", html)                              # level 1 videos too
        self.assertNotIn("Sending referrals in athenaOne", html)  # athenaOne isn't assigned
        self.assertIn("/stream/", html)                           # posters use private links
        r = self.client.get("/library/?system=ecw")
        html = r.content.decode()
        self.assertIn("Calling patients with lab results", html)
        self.assertNotIn("Breaches and incidents", html.split("All your videos")[-1] if "All your videos" in html else html)
        self.assertIn("eClinicalWorks videos", html)
        r = self.client.get("/library/?q=lab+results")
        self.assertContains(r, "Calling patients with lab results")
        self.assertNotContains(r, "Creating a new patient chart")
        assign_program(self.user, Program.objects.get(slug="ehr-athena"))
        self.assertContains(self.client.get("/library/?system=athena"), "Sending referrals in athenaOne")

    def test_home_shows_levels_and_systems(self):
        assign_program(self.user, Program.objects.get(slug="ehr-ecw"))
        r = self.client.get("/")
        self.assertContains(r, "Level 1 · Core curriculum")
        self.assertContains(r, "Level 2 · EHR system")
        self.assertContains(r, 'class="sys sys-ecw"')
        self.assertContains(r, "Academy")

    def test_pass_mark_is_90_everywhere(self):
        self.assertEqual(set(Course.objects.values_list("pass_percent", flat=True)), {90})
        self.assertEqual(Course.objects.get(slug="golive-mock-call-audit").mock_pass_percent, 90)

    def test_every_test_asks_ten(self):
        for c in Course.objects.filter(is_published=True):
            if c.questions.exists():
                self.assertEqual(c.quiz_length, 10, c.slug)
                self.assertGreaterEqual(c.questions.count(), 14, c.slug)   # room for a retake to change

    def test_answer_length_gives_no_clue(self):
        """The right answer must not stand out as the longest option."""
        total = longest = 0
        for c in Course.objects.filter(questions__isnull=False).distinct():
            n = top = 0
            for q in c.questions.prefetch_related("choices"):
                lens = [(len(ch.text), ch.is_correct) for ch in q.choices.all()]
                right = max(n_ for n_, ok in lens if ok)
                n += 1
                top += all(n_ < right for n_, ok in lens if not ok)
            if n >= 10:
                self.assertLess(top / n, 0.5, c.slug)
            total += n
            longest += top
        self.assertLess(longest / total, 0.35)
