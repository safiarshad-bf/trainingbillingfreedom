"""The VMA Training MCQ Bank (vma_question_bank.csv, 120 questions, review date Nov 16 2026), mapped onto portal courses.

Each bank question joins the question pool of the course that teaches it, next to the questions written for the
videos. A course with a `quiz_size` asks that many per attempt and swaps about a third on every retake.

Not imported: G01 (VMA-115 to VMA-120). They test the go-live rules themselves (HIPAA 90%, the four gates,
evaluator sign-offs), which the portal enforces, and the Go-Live courses are hands-on, with no test.
"""
import csv
from pathlib import Path

BANK_FILE = Path(__file__).resolve().parent / "vma_question_bank.csv"

# Whole bank sections that map to one course
SECTION_COURSE = {
    "C02": "core-plan-types",
    "C03": "core-patient-costs",
    "C05": "core-phone-etiquette",
    "C06": "core-caller-verification",
    "C07": "core-triage-escalation",
    "C08": "core-voip",
    "C09": "core-ecw",
    "C10": "core-payer-portals",
    "C11": "hipaa-privacy-security",
}

# Sections split by topic, question by question
QUESTION_COURSE = {
    # C01 Healthcare systems and insurance
    "VMA-001": "core-providers-payers",
    **{f"VMA-{n:03d}": "core-insurance-basics" for n in range(2, 9)},
    # C04 Revenue cycle, coding and VMA responsibilities
    "VMA-025": "core-us-healthcare", "VMA-026": "core-us-healthcare", "VMA-032": "core-us-healthcare",
    "VMA-029": "core-providers-payers",
    "VMA-027": "core-terminology-coding", "VMA-028": "core-terminology-coding",
    "VMA-030": "core-terminology-coding", "VMA-031": "core-terminology-coding",
    # R01 Front desk and scheduling
    "VMA-079": "fd-calendar-rules", "VMA-081": "fd-calendar-rules", "VMA-085": "fd-calendar-rules",
    "VMA-080": "fd-new-patient-intake", "VMA-086": "fd-new-patient-intake",
    "VMA-082": "fd-cancel-noshow", "VMA-083": "fd-cancel-noshow", "VMA-087": "fd-cancel-noshow",
    "VMA-084": "fd-reminder-campaigns",
    # R02 Insurance and prior authorization
    "VMA-088": "core-payer-portals",
    "VMA-089": "ins-prior-auth", "VMA-090": "ins-prior-auth", "VMA-091": "ins-prior-auth",
    "VMA-094": "ins-prior-auth", "VMA-096": "ins-prior-auth",
    "VMA-092": "ins-referrals", "VMA-093": "ins-referrals", "VMA-095": "ins-referrals",
    # R03 Billing and back office
    "VMA-097": "bill-charge-entry", "VMA-098": "bill-charge-entry",
    "VMA-099": "bill-denials-eob", "VMA-100": "bill-denials-eob", "VMA-101": "bill-denials-eob", "VMA-105": "bill-denials-eob",
    "VMA-102": "bill-ar-calls",
    "VMA-103": "bill-patient-statements", "VMA-104": "bill-patient-statements",
    # R04 Clinical support and scribing
    "VMA-106": "clin-soap-notes", "VMA-107": "clin-soap-notes", "VMA-108": "clin-soap-notes", "VMA-114": "clin-soap-notes",
    "VMA-109": "clin-med-rec", "VMA-110": "clin-med-rec", "VMA-111": "clin-med-rec", "VMA-113": "clin-med-rec",
    "VMA-112": "clin-refills",
}
SKIPPED_SECTIONS = {"G01"}


def bank_questions():
    """{course slug: [question dicts]} in bank order."""
    out = {}
    with open(BANK_FILE, encoding="utf-8-sig", newline="") as fh:
        for r in csv.DictReader(fh):
            if r["course_id"] in SKIPPED_SECTIONS:
                continue
            ref = r["question_id"].strip()
            slug = QUESTION_COURSE.get(ref) or SECTION_COURSE.get(r["course_id"])
            if not slug:
                raise ValueError(f"{ref}: no course mapped for bank section {r['course_id']}")
            options = [r[f"option_{x}"].strip() for x in "abcd"]
            correct = "ABCD".index(r["correct_answer"].strip().upper())
            if options[correct] != r["correct_answer_text"].strip():
                raise ValueError(f"{ref}: answer key doesn't match option {r['correct_answer']}")
            out.setdefault(slug, []).append(dict(
                topic=r["topic"].strip(), text=r["question"].strip(), options=options, correct=correct,
                explanation=r["explanation"].strip(), critical=r["critical_safety"].strip().lower() == "yes", ref=ref))
    return out
