"""BillingFreedom® Academy curriculum: programs (by level), courses, video modules, quizzes, hands-on tasks, mock calls.

Edit here and re-run `python manage.py seed_trainings` (safe to re-run: records are matched by slug/order,
so existing progress, attempts and certificates are kept). Day-to-day edits can also be made in /django-admin/.
"""
import json
from pathlib import Path

from .question_bank import bank_questions
from .academy import (ATHENA_MODULES, ATHENA_QUESTIONS, CATEGORIES, ECW_MODULES, ECW_QUESTIONS, MOCK_MODULES, MOCK_QUESTIONS,
                      PA_MODULES, PA_QUESTIONS, REF_MODULES, REF_QUESTIONS)
from .insurance import (N1, N2, N3, N4, N5, N6, N7, N8, N9, N10, Q_INSURANCE, Q_PLANS, Q_PROVIDERS, DUR, mod as ins_mod)

HERE = Path(__file__).resolve().parent
V = "videos/"


def note(html, kind="info"):
    return f'<div class="note{" info" if kind == "info" else ""}"><div>{html}</div></div>'


def q(topic, text, options, correct, explanation, critical=False):
    return dict(topic=topic, text=text, options=options, correct=correct, explanation=explanation, critical=critical)


# =============================================================================== HIPAA (from the HIPAA training)
_h = json.loads((HERE / "hipaa.json").read_text())
_HIPAA_DUR = [152.267, 177.033, 96.4, 176.833, 114.1, 173.533, 161.5, 131.4, 160.133]
_HIPAA_TOPIC = {m["id"]: m["title"] for m in _h["modules"]}
HIPAA_MODULES = [dict(title=m["title"], summary=m["blurb"], video=f"{V}hipaa-m{i}.mp4", poster=f"{V}hipaa-m{i}.jpg",
                      duration=_HIPAA_DUR[i - 1],
                      notes=m["html"].replace("The assessment has 25 questions; you need <b>20 correct (80%)</b>",
                                              "The assessment has 10 questions; you need <b>9 correct (90%)</b>"))
                 for i, m in enumerate(_h["modules"], 1)]
HIPAA_QUESTIONS = [q(_HIPAA_TOPIC.get(x["m"], ""), x["q"], x["o"], x["a"], x["e"]) for x in _h["questions"]]


# =============================================================================== VMA CORE — module notes
N_HEALTHCARE = """
<p class="lead">Every visit involves three players: the <b>patient</b> who receives care, the <b>provider</b> who gives it, and the <b>payer</b> who pays for it.</p>
<div class="cards">
  <div class="c"><span class="tag">Patient</span><h4>Receives care</h4><p>Covered under their own policy, or as a dependent on someone else's.</p></div>
  <div class="c"><span class="tag">Provider</span><h4>Gives care</h4><p>Doctors and other clinicians. Clinics and hospitals are providers too.</p></div>
  <div class="c"><span class="tag">Payer</span><h4>Pays for care</h4><p>Insurance companies and government programs: Blue Cross, Aetna, Medicare, Medicaid.</p></div>
</div>
<h3>Words you'll hear every day</h3>
<ul>
  <li><b>Subscriber</b> (policy holder): the person the insurance is under. A spouse or child can be covered as a dependent.</li>
  <li><b>Guarantor</b>: the person responsible for paying the bill. Usually the patient, or a parent for a child.</li>
  <li><b>Claim</b>: the bill sent to the payer. It says who the patient is, what was done, and why.</li>
  <li><b>A/R</b> (accounts receivable): money owed to the practice that hasn't been paid yet.</li>
</ul>
<h3>The revenue cycle</h3>
<ol class="steps">
  <li><span><b>Scheduling.</b> The patient calls to book, reschedule or cancel.</span></li>
  <li><span><b>Front desk.</b> Copays collected, documents scanned, consent forms signed.</span></li>
  <li><span><b>Demographic entry.</b> Name, date of birth, address, phone, guarantor, emergency contact, insurance, pharmacy.</span></li>
  <li><span><b>Eligibility &amp; verification.</b> Is the insurance active, and what will the patient owe?</span></li>
  <li><span><b>Medical coding.</b> Codes for what the doctor did, and why.</span></li>
  <li><span><b>Claim billing.</b> The claim goes to the payer through a clearinghouse.</span></li>
  <li><span><b>Payment posting.</b> Copays and insurance payments are posted to the account.</span></li>
  <li><span><b>Payments, denials &amp; patient balances</b> come back from the payer.</span></li>
  <li><span><b>A/R follow-up.</b> The team works denials and unpaid balances until every claim is resolved.</span></li>
</ol>
""" + note("<b>Steps 1 to 4 are VMA work.</b> A claim is only as good as the information collected at the front. A misspelled last name, a date of birth with the day and month swapped, or an old insurance card gets the claim denied. Always read details back to the patient.") + """
<h3>Demographics to collect</h3>
<div class="chips"><span>Full legal name, exactly as on the insurance card</span><span>Date of birth (MM/DD/YYYY)</span><span>Sex</span><span>Address</span><span>Phone and email</span><span>Insurance company, member ID, group number</span><span>Subscriber's name and date of birth</span><span>Guarantor</span><span>Preferred pharmacy</span><span>Emergency contact</span></div>
<h3>Your role as a VMA</h3>
<p>A virtual medical assistant does the practice's front-office work remotely: answering calls, scheduling, refill requests, routing lab results, prior authorizations, EHR data entry, eligibility checks, medical records, portal messages and patient payments.</p>
<p>You work for BillingFreedom® on a secured company computer, but <b>to the patient you are the practice's front office</b>. You work the practice's hours in its time zone: if it opens at 8:00 AM Central, you're on the phones at 8:00 AM Central.</p>
"""

N_PCP = """
<p class="lead">Doctors fall into two groups: <b>primary care providers</b> and <b>specialists</b>. The difference decides whether a referral is needed.</p>
<div class="cards">
  <div class="c"><span class="tag">PCP</span><h4>First point of contact</h4><p>Family medicine, internal medicine, pediatrics, general practice. Checkups, common illnesses, long-term care, and referrals to specialists.</p></div>
  <div class="c"><span class="tag">Specialist</span><h4>One area of the body or condition</h4><p>OB/GYN, cardiology, endocrinology, dermatology, orthopedics and more.</p></div>
</div>
<h3>Scheduling with a specialist</h3>
<ul>
  <li><b>HMO or POS patient:</b> usually needs a referral from the PCP first. Ask for the PCP's name and check the referral is on file before the visit.</li>
  <li><b>PPO patient:</b> can usually book directly.</li>
  <li><b>OB/GYN is a special case:</b> under federal rules most plans must let women see an in-network OB/GYN for OB/GYN care without a PCP referral. Procedures may still need authorization, so always verify. Many OB/GYNs also act as a woman's primary doctor.</li>
  <li>Always ask the <b>reason for the visit</b>, and for any records, labs or imaging from the referring doctor.</li>
</ul>
"""

N_COSTS = """
<p class="lead">When a patient asks what they owe, these five terms are the answer.</p>
<div class="cards">
  <div class="c"><span class="tag">Premium</span><h4>Monthly cost of having insurance</h4><p>Paid whether or not the patient sees a doctor. If premiums aren't paid, coverage can end.</p></div>
  <div class="c"><span class="tag">Deductible</span><h4>Paid first, each year</h4><p>What the patient pays for covered services before the plan starts paying. Usually resets January 1.</p></div>
  <div class="c"><span class="tag">Copay</span><h4>Flat fee per visit</h4><p>For example $25, usually paid at the time of service. Can differ for PCP, specialist, urgent care and ER.</p></div>
  <div class="c"><span class="tag">Coinsurance</span><h4>A percentage, after the deductible</h4><p>The patient and the plan share the bill, for example 20% / 80%.</p></div>
  <div class="c"><span class="tag">Out-of-pocket max</span><h4>The ceiling</h4><p>The most a patient pays in a plan year. After that, the plan pays 100% of covered services.</p></div>
</div>
<h3>Worked examples</h3>
<ul>
  <li><b>Deductible:</b> Jane's yearly deductible is $2,000. Until she has paid $2,000 toward covered care, she pays 100% and the plan pays 0% (preventive visits, like an annual wellness exam, are often covered at no cost).</li>
  <li><b>Coinsurance:</b> Jane met her deductible in June. In July she needs an MRI with an allowed amount of $2,000 and 20% coinsurance. Jane pays <b>$400</b>; the plan pays <b>$1,600</b>.</li>
  <li><b>Out-of-pocket max:</b> once Jane's deductible, coinsurance and copays reach her plan's maximum, she owes nothing more for covered care that year.</li>
</ul>
<p><b>The order:</b> deductible first, then coinsurance, until the out-of-pocket maximum. Copays are paid along the way and usually count toward the maximum.</p>
""" + note("<b>Never guess an amount.</b> Tell the patient what their benefits show, and that the final amount depends on how their insurance processes the claim. The copay on the card can be out of date, so confirm it during verification and tell the patient what to bring.", "warn") + """
<h3>What to say</h3>
<p class="script"><b>Patient:</b> “How much will I owe?”<br><b>You:</b> “Based on your benefits, your specialist copay is $40, and you've met $600 of your $1,500 deductible. The final amount depends on how your insurance processes the claim, and you'll get a statement if anything is left.”</p>
"""

N_PHONE = """
<p class="lead">How you write names, say titles and handle the call is how patients judge the whole practice.</p>
<h3>Names and dates</h3>
<ul>
  <li>In the EHR, names are <b>Last, First</b>: Maria Gonzalez is entered and searched as <b>Gonzalez, Maria</b>.</li>
  <li>Ask the patient to <b>spell both names</b>. Enter the legal name exactly as on the insurance card, including hyphens and two last names (Garcia-Lopez).</li>
  <li>Date of birth is <b>MM/DD/YYYY</b>: March 4, 1990 is <b>03/04/1990</b>. Always read it back.</li>
  <li>Goes by another name (Liz for Elizabeth)? Keep the legal name in the record and add the preferred name in the preferred-name field or a note.</li>
</ul>
<h3>Titles: title + last name until told otherwise</h3>
<div class="tw"><table><thead><tr><th>Title</th><th>Use for</th><th>Example</th></tr></thead><tbody>
  <tr><td><b>Mr.</b></td><td>Adult men</td><td>“Thank you, Mr. Lee.”</td></tr>
  <tr><td><b>Ms.</b></td><td>Adult women. The safe default: it doesn't depend on marriage</td><td>“Ms. Gonzalez, I found an opening.”</td></tr>
  <tr><td><b>Mrs.</b></td><td>A married woman, <b>only if she uses it herself</b></td><td>She says “This is Mrs. Johnson.”</td></tr>
  <tr><td><b>Miss</b></td><td>Girls and young women, or a woman who introduces herself as Miss</td><td>“Miss Patel, your mom can join the call.”</td></tr>
</tbody></table></div>
<p>Not sure? Use the full name (“Thank you, Jordan Taylor”) or ask: “How would you like me to address you?” Once you know, use it every time. Never first names without permission, and never “honey”, “sweetie” or “dear”.</p>
<h3>The greeting</h3>
<p class="script">“Thank you for calling <b>[practice name]</b>. This is <b>[your name]</b>. How may I help you today?”</p>
<p>Answer within three rings, smile (they can hear it), speak slowly and clearly, and always use the practice's name, never BillingFreedom®.</p>
<h3>Every call in six steps</h3>
<ol class="steps">
  <li><span><b>Greet</b> with the script.</span></li>
  <li><span><b>Listen</b> and let the caller finish. “I'd be happy to help you with that.”</span></li>
  <li><span><b>Verify.</b> “May I have your full name and date of birth, please?”</span></li>
  <li><span><b>Help.</b> Find the patient, update Info, schedule, and document what you did.</span></li>
  <li><span><b>Recap.</b> “Let me read that back: Tuesday, November 17th at 10:00 AM with Dr. Carter.”</span></li>
  <li><span><b>Close.</b> “Is there anything else I can help you with today?” Thank them, and let the patient hang up first.</span></li>
</ol>
<h3>Holding a call</h3>
<ol class="steps">
  <li><span><b>Ask and wait for the yes.</b> “May I place you on a brief hold while I check Dr. Carter's schedule?”</span></li>
  <li><span><b>Say why and how long.</b> “This should take about one minute.”</span></li>
  <li><span><b>Check back every 30–60 seconds.</b> “Thank you for holding, Ms. Gonzalez. I'm still checking. May I place you back on hold for one more minute?”</span></li>
  <li><span><b>Return with thanks.</b> “Thank you so much for holding. I found an opening.”</span></li>
</ol>
<div class="dd">
  <div class="do"><h4>Transfers</h4><ul><li>Tell the caller who you're transferring them to and why.</li><li>Give the next person a short summary so the patient doesn't repeat themselves.</li></ul></div>
  <div class="dont"><h4>Never</h4><ul><li>Hold someone mid-sentence</li><li>Hold longer than two minutes without checking back (offer a callback instead)</li><li>Put a caller with an emergency on hold</li></ul></div>
</div>
""" + note("<b>Emergencies:</b> chest pain, trouble breathing, heavy bleeding, or a pregnant patient with severe pain or less fetal movement. <b>Do not schedule.</b> Tell them to call 911 or go to the nearest ER, and alert clinical staff right away, following the practice's triage protocol.", "warn")

N_ECW = """
<p class="lead">Many client practices use <b>eClinicalWorks (eCW)</b> as their EHR. The training screens are simplified; your practice's eCW may look a little different, but the ideas are the same.</p>
<div class="tw"><table><thead><tr><th>Screen</th><th>What it's for</th><th>Remember</th></tr></thead><tbody>
  <tr><td><b>Patient Lookup</b></td><td>Finding a patient</td><td>Search <b>Last, First</b>, or by phone, DOB or account number. Always search before creating anyone new. Pick the patient by <b>date of birth</b>, never by name alone.</td></tr>
  <tr><td><b>Info</b></td><td>Patient Information: the demographics</td><td>Name, DOB, sex, address, phones, email (required fields have a star); primary and secondary insurance with member ID and subscriber; PCP and referring provider; pharmacy, language and emergency contact under Additional Information.</td></tr>
  <tr><td><b>Hub</b></td><td>Patient Hub: one-page dashboard</td><td>Upcoming (next in bold) and past appointments, alerts and billing alerts, and quick buttons: New Appointment, New Telephone Encounter, Encounters, Letters, Medical Record.</td></tr>
  <tr><td><b>Resource Schedule</b></td><td>The doctor's calendar</td><td>Columns are providers or resources, rows are time slots. Shaded blocks (lunch, rounds) are off-limits unless the office says so. Double-click an open slot to book.</td></tr>
  <tr><td><b>Appointment window</b></td><td>Details of the visit</td><td>Patient, provider, facility, date, start time, <b>visit type</b> (sets the length), reason, general notes, and status.</td></tr>
</tbody></table></div>
""" + note("<b>Info is who the patient is. Hub is everything happening with the patient.</b>") + """
<h3>Notes and statuses</h3>
<ul>
  <li>Write verification results, referral or authorization status, and anything the office needs in the <b>general notes</b>.</li>
  <li>New appointments are <b>pending (PEN)</b>. During the day staff change them to arrived, then checked out.</li>
  <li>Duplicate charts cause denied claims and safety problems. Search first, every time.</li>
</ul>
<div class="dd">
  <div class="do"><h4>Reschedule / cancel</h4><ul><li><b>Reschedule:</b> mark the old appointment <b>rescheduled</b> (with a note) and book a new one.</li><li><b>Cancel:</b> mark it <b>cancelled</b> and write the reason.</li></ul></div>
  <div class="dont"><h4>Never</h4><ul><li>Delete an appointment. The office needs the history for its no-show and cancellation reports.</li></ul></div>
</div>
"""

N_LIVE = """
<p class="lead">The full call, start to finish: Sana books a new patient for Dr. Emily Carter at Lakeview Women's Health.</p>
<ol class="steps">
  <li><span><b>Greet and listen.</b> “Thank you for calling Lakeview Women's Health. This is Sana. How may I help you today?”</span></li>
  <li><span><b>Verify and spell.</b> Full name and date of birth, then the spelling of the last name.</span></li>
  <li><span><b>Search before creating.</b> Even though Maria says she's new, Sana searches <b>Gonzalez, Maria</b>. Three results, none with DOB 03/04/1990, so she clicks <b>New</b>.</span></li>
  <li><span><b>Demographics and insurance.</b> Address and best phone; insurance company, member ID, plan type (PPO, so no referral), subscriber, and whether there's other insurance.</span></li>
  <li><span><b>Hold the right way.</b> Asks permission, says why and how long, waits for the yes.</span></li>
  <li><span><b>Book.</b> Double-clicks the open slot, checks the patient, picks the visit type <i>New Patient Annual Exam</i>, leaves status pending, writes a general note.</span></li>
  <li><span><b>Recap and prepare the patient.</b> Date, time, doctor and location; arrive 15 minutes early with photo ID, insurance card and medication list.</span></li>
  <li><span><b>Close.</b> “Is there anything else I can help you with today?”</span></li>
  <li><span><b>After the call:</b> verify eligibility and benefits and add the copay and deductible to the appointment note.</span></li>
</ol>
<h3>The second call: a spouse asks</h3>
<div class="scen">
  <div><div class="q">David says he's Maria's husband and wants her appointment time moved to Thursday. No authorization is on file.</div>
  <div class="a"><b>Right move:</b> “To protect your wife's privacy, I'm not able to share or change her appointment without her authorization. Could Maria give us a call? She can also add you as an authorized contact.”</div></div>
  <div><div class="q">Maria calls back herself to reschedule.</div>
  <div class="a"><b>Right move:</b> verify her full name and DOB, open the appointment from the Hub, mark it <b>rescheduled</b> with a note, and book Thursday at 9:00 AM. Never delete the old one.</div></div>
</div>
<h3>Recap of the whole VMA foundation</h3>
<div class="chips"><span>The revenue cycle starts with you</span><span>Know Medicare, Medicaid, commercial, HMO vs PPO</span><span>Verify two identifiers</span><span>Protect PHI, always</span><span>Explain costs clearly, never guess</span><span>Check referrals for specialists</span><span>Last, First</span><span>Ms. by default</span><span>Ask before you hold</span><span>Search before you create</span><span>Never delete an appointment</span></div>
"""

# =============================================================================== VMA CORE — quizzes
Q_HEALTHCARE = [
    q("The three players", "In a US healthcare visit, who is the payer?",
      ["The patient, who pays the copay, deductible and coinsurance at the visit", "The doctor or clinic that bills for the visit", "The insurance company or government program that pays for the care", "The clearinghouse that checks the claim and sends it on"], 2,
      "The payer pays for care: Blue Cross, Aetna, Medicare and Medicaid are all payers."),
    q("Key terms", "What is the subscriber?",
      ["The person whose name the insurance is under (the policy holder)", "Whoever is the patient at the visit, even if they're covered as a dependent", "The person who pays the practice's bill for the visit", "The employer that buys the group health plan for its staff"], 0,
      "A spouse or child can be covered under the subscriber's policy as a dependent."),
    q("Key terms", "What is the guarantor?",
      ["The person whose name the insurance is under", "The person responsible for paying the bill", "The insurance company that guarantees payment", "The emergency contact listed in the patient's chart"], 1,
      "The guarantor is usually the patient, or a parent for a child."),
    q("Revenue cycle", "Which steps of the revenue cycle are VMA territory?",
      ["Medical coding, claim billing and payment posting for every visit the practice sees", "Payment posting, denials and A/R follow-up with the insurance companies", "Scheduling, front desk, demographic entry and eligibility verification", "Clinical documentation, coding and submitting claims to the clearinghouse"], 2,
      "Steps 1–4. When they're right, everything after them goes smoothly."),
    q("Key terms", "What does A/R mean?",
      ["Authorization required: a visit the plan must approve first", "Accounts receivable: money owed to the practice", "Adjustment and refund: money the practice gives back to patients", "Appointment reminder: the call made before each visit"], 1,
      "The A/R team works denials and unpaid balances until every claim is resolved."),
    q("Demographics", "A patient was born on March 4, 1990. How is that entered?",
      ["04/03/1990", "1990/04/03", "03/04/1990", "4-3-90"], 2,
      "US dates are month/day/year: MM/DD/YYYY. Read it back to the patient to confirm."),
    q("Demographics", "Which of these is one of the most common reasons claims are denied?",
      ["The claim was sent the day after the visit instead of the same day", "A small demographic error, like a misspelled last name or swapped date of birth", "The copay was collected after the visit instead of at check-in", "The appointment was booked online instead of over the phone"], 1,
      "A claim is only as good as the information collected at the front."),
    q("Your role", "The client practice opens at 8:00 AM Central time. When should you be logged in and on the phones?",
      ["8:00 AM Central time", "8:00 AM in your local time", "8:00 AM Eastern time", "Whenever the first call comes in"], 0,
      "VMAs follow the doctor's time zone and schedule."),
]

Q_COSTS = [
    q("Terms", "What is a deductible?",
      ["The monthly amount the patient pays to keep the insurance active", "A fixed fee the patient pays at each visit, set by the plan for that type of visit", "The amount the patient pays for covered services each year before the plan starts paying", "The percentage of the allowed amount the patient pays once the plan starts paying"], 2,
      "Deductibles usually reset every January 1."),
    q("Terms", "What is a premium?",
      ["What the patient pays every month to keep the insurance active", "The doctor's full fee for the visit, before any insurance discount", "The amount the patient still owes after insurance pays the claim", "The fixed amount the patient pays at check-in"], 0,
      "It's owed whether or not the patient sees a doctor; if it isn't paid, coverage can end."),
    q("Terms", "What is a copay?",
      ["A percentage of the allowed amount that the patient pays after the deductible", "A fixed, flat amount for a visit, usually paid at the time of service", "The most the patient will pay out of pocket for covered care in a year", "A refund the plan sends the patient after the claim is paid"], 1,
      "The copay can differ for PCP, specialist, urgent care and ER visits."),
    q("Coinsurance", "Jane has met her deductible. Her MRI's allowed amount is $2,000 and her coinsurance is 20%. What does Jane pay?",
      ["$1,600", "$20", "$2,000", "$400"], 3,
      "20% of $2,000 is $400; the plan pays the other 80%, $1,600."),
    q("Deductible", "Jane's deductible is $2,000 and she has paid $500 toward it this year. A covered sick visit has an allowed amount of $300. Who pays?",
      ["Jane pays the $300, and it counts toward her deductible", "The plan pays all $300, since sick visits aren't subject to the deductible", "Jane pays 20% ($60) and the plan pays the other 80% ($240)", "Nobody pays yet: the claim waits until her deductible is met"], 0,
      "Until the deductible is met, the patient pays 100% of covered services (preventive care is often an exception)."),
    q("Out-of-pocket max", "What happens when a patient reaches the out-of-pocket maximum?",
      ["The deductible starts over and the patient begins paying again", "The plan pays 100% of covered services for the rest of the plan year", "The patient's coverage ends until the next plan year begins", "Copays end, but the patient still pays coinsurance on every covered service"], 1,
      "Order: deductible, then coinsurance, until the out-of-pocket maximum."),
    q("Talking to patients", "A patient asks, “Exactly how much will I owe?” What's the best answer?",
      ["Give your best guess from similar visits so she isn't worried, and tell her it's usually close", "Tell her what her benefits show, and that the final amount depends on how her insurance processes the claim", "Tell her it will be $0 because she has insurance", "Say you can't discuss money, and transfer her to billing without checking her benefits"], 1,
      "Never guess an amount."),
    q("Deductible", "Why do patients often owe more early in the year?",
      ["Doctors raise their prices every January", "Copays double during flu season", "Deductibles usually reset on January 1", "Medicare stops paying claims for the first quarter"], 2,
      "A new plan year means the patient starts paying toward the deductible again."),
]

Q_PHONE = [
    q("Names", "How is the patient Maria Gonzalez entered and searched in the EHR?",
      ["Maria Gonzalez", "Gonzalez, Maria", "MARIA G.", "Gonzalez Maria (no comma)"], 1,
      "Last name, comma, first name."),
    q("Dates", "What date of birth format do US practices use?",
      ["DD/MM/YYYY", "YYYY/MM/DD", "MM/DD/YYYY", "DD-MM-YY"], 2,
      "March 4, 1990 is 03/04/1990. Always read it back."),
    q("Titles", "You're speaking with an adult woman and don't know if she's married. How do you address her?",
      ["Mrs. + last name", "Miss + first name", "Her first name", "Ms. + last name"], 3,
      "Ms. doesn't depend on marriage, so it's the safe default."),
    q("Titles", "When should you use “Mrs.”?",
      ["For every adult woman, as a sign of respect", "Only if she uses it herself", "Only if you know she's married", "Never; use her first name instead"], 1,
      "For example, when she introduces herself as Mrs. Johnson."),
    q("Names", "Elizabeth Moore says, “Please call me Liz.” What do you do?",
      ["Change her legal name to Liz in the chart so everyone uses it", "Keep Elizabeth as the legal name, add Liz as the preferred name, and use it", "Keep calling her Elizabeth, because staff must use the legal name on her insurance card", "Call her Liz, but don't record it anywhere in the chart, since it isn't her legal name"], 1,
      "The legal name must match the insurance card; the preferred name goes in its own field or a note."),
    q("Greeting", "Which is the correct greeting?",
      ["“Thank you for calling [practice name]. This is [your name]. How may I help you today?”", "“Thank you for calling BillingFreedom®. This is [your name]. How may I help you today?”", "“Hello, [practice name], what's this about?”", "“Hi, this is [your name]. What can I do for you?”"], 0,
      "Always answer with the practice's name. To the patient, you are the practice's team."),
    q("Hold", "What must you do before placing a caller on hold?",
      ["Tell them you're placing them on hold, then press hold right away", "Ask permission and wait for the answer, then say why and about how long", "Say “one moment, please” and put them on hold while you look it up", "Transfer them to a coworker instead, so they don't have to wait"], 1,
      "Then check back every 30 to 60 seconds."),
    q("Hold", "You've had a caller on hold for a minute and still need more time. What do you do?",
      ["Leave them on hold until you're done; checking back interrupts your work and makes the call take even longer", "Hang up and call them back when you have the answer, without telling them", "Check back, thank them, and ask to hold for one more minute, or offer a callback if it will take longer", "Transfer them to whoever is available, so someone else can finish the call"], 2,
      "Never hold longer than two minutes without checking back."),
    q("Transfers", "How do you transfer a call the right way?",
      ["Transfer the call as quickly as possible, so the caller can explain everything to the next person", "Tell the caller who you're transferring them to and why, and give the next person a quick summary", "Give the caller the department's direct number and ask them to call it instead", "Put them on hold and transfer to the first person who picks up"], 1,
      "The patient shouldn't have to repeat themselves."),
    q("Emergencies", "A pregnant caller says she has severe pain and the baby is moving less. What do you do?",
      ["Book her the first appointment this afternoon, mark it urgent, and tell her to call back if the pain gets worse before then", "Take a detailed message and send it to the doctor, who will call her back tomorrow", "Put her on hold while you find a nurse to speak with her, so she gets the right advice", "Don't schedule: tell her to call 911 or go to the nearest ER, and alert clinical staff right away per the triage protocol"], 3,
      "Never put an emergency on hold or schedule it as routine."),
]

Q_ECW = [
    q("Patient Lookup", "A caller says she's a new patient. What do you do before creating her chart?",
      ["Create the new patient right away, since she says she's new", "Search Patient Lookup first, to avoid a duplicate chart", "Check her eligibility first, then create the chart", "Ask the office manager to create the chart for her"], 1,
      "Duplicate charts cause denied claims and safety problems."),
    q("Patient Lookup", "Patient Lookup shows three patients named “Gonzalez, Maria.” How do you choose the right one?",
      ["Pick the first one", "Pick the one with the most visits", "Match the date of birth", "Ask her to choose from the names"], 2,
      "Never pick a patient by name alone."),
    q("Hub vs Info", "Which screen shows the patient's appointments, alerts and quick buttons like New Telephone Encounter?",
      ["The Patient Hub", "Patient Information (Info)", "The Resource Schedule", "Patient Lookup"], 0,
      "Info is who the patient is. Hub is everything happening with the patient."),
    q("Hub vs Info", "A patient gives you a new address and a new insurance card. Where do you update them?",
      ["In the appointment's general notes", "In Info (Patient Information)", "In a telephone encounter only", "Nowhere; the front desk does it"], 1,
      "Update Info right away and confirm it with the patient every time they schedule."),
    q("Appointment window", "Why does choosing the right visit type matter?",
      ["It sets how long the appointment is", "It decides which insurance is billed", "It's used only for the practice's reports", "It sets the patient's copay amount for that visit"], 0,
      "A new-patient annual exam needs more time than a follow-up."),
    q("Appointment window", "What status does a newly booked appointment have?",
      ["Arrived", "Checked out", "Pending (PEN)", "Cancelled"], 2,
      "Staff change it to arrived, then checked out, during the day."),
    q("Reschedule & cancel", "A patient cancels her appointment. What do you do?",
      ["Delete the appointment to free the slot", "Mark it cancelled and write the reason", "Leave it, and she'll be marked a no-show", "Move it to next week so she keeps a visit"], 1,
      "Never delete an appointment; the office needs the history."),
    q("Reschedule & cancel", "How do you reschedule an appointment?",
      ["Delete the old appointment and book a new one at the time the patient wants", "Change the date and time on the existing appointment, and add a note saying it was moved", "Mark the old appointment rescheduled with a note, and book a new one", "Ask the patient to call back when she knows her new date"], 2,
      "The old appointment stays in the history."),
    q("Live call", "A husband calls to move his wife's appointment. No authorization is on file. What do you say?",
      ["Move it, since he's her husband and knows her schedule", "Tell him the current appointment time, but don't move it until she calls", "Explain you can't share or change it without her authorization, and ask her to call or add him as an authorized contact", "Move it once he confirms her full name, date of birth and address, and add a note that her husband called to change it"], 2,
      "Knowing her details isn't authorization."),
    q("Live call", "Where do you write the verification results and the referral or authorization status?",
      ["In the appointment's general notes", "On a sticky note on your monitor", "In your own tracking spreadsheet", "In the insurance tab's comments"], 0,
      "So the front desk and the billing team can see them."),
]

# =============================================================================== hands-on tasks
T_EHR = [
    ("Find patients the right way",
     "In the practice's sandbox (test) EHR, find three test patients your evaluator gives you: search by Last, First; then by date of birth; then by phone number.\n"
     "When several patients share a name, choose the right one by date of birth and say out loud how you confirmed it."),
    ("Register a new patient without creating a duplicate",
     "Search first. Then create the test patient with complete demographics: legal name exactly as on the card, DOB (MM/DD/YYYY), sex, address, phones, email, "
     "primary insurance with member ID, group number and subscriber, PCP, preferred pharmacy and emergency contact. Read every detail back."),
    ("Update demographics and insurance",
     "For an existing test patient: change the address and phone, add a secondary insurance with the correct subscriber, and put the plans in the right primary/secondary order (COB). "
     "Show your evaluator where each change was saved."),
    ("Scan and index documents",
     "Upload a sample insurance card (front and back) and a sample referral letter into the patient's chart. Use the correct document category, date and description so anyone can find them."),
    ("Document a call and route a task",
     "Create a telephone encounter for a refill request and for a message for the nurse. Use clear, professional wording (who called, what they asked, callback number), "
     "assign it to the right person, and set the priority. Explain how you would route an urgent clinical symptom instead."),
    ("Book, reschedule and cancel correctly",
     "Book an appointment with the correct provider, visit type and general note. Then reschedule it (old one marked rescheduled with a note, new one booked) "
     "and cancel another (marked cancelled with the reason). Never delete."),
    ("Chart documentation basics",
     "Add eligibility results (active, copay, deductible and amount met, referral/authorization status) to an appointment note, and add an alert the practice uses "
     "(for example authorized contacts or a balance due). Your note should say who, what and when."),
]

T_VOIP = [
    ("Sign in and manage your queue",
     "Sign in to the practice's phone system (for example RingCentral), set your status to Available, join and leave the call queue, and find your extension and the practice's key extensions (nurse, billing, manager)."),
    ("Hold and retrieve a call",
     "On a test call, use the hold script: ask permission and wait for the yes, say why and how long, check back within 60 seconds, and return with thanks."),
    ("Warm transfer",
     "Transfer a test call to your evaluator as a warm transfer: tell the caller who you're connecting them to and why, speak to the receiving person first with a short summary, then complete the transfer."),
    ("Cold (blind) transfer",
     "Transfer a test call directly to a department line where the practice allows it (for example billing). Tell the caller where you're sending them and why before you transfer."),
    ("Voicemail and callbacks",
     "Check the voicemail box, return calls in the practice's time frame, and leave a HIPAA-safe message: your name, the practice name and a callback number only."),
    ("Call dispositions and notes",
     "After each test call, tag the correct disposition (for example Scheduled, Rescheduled, Message taken, Transferred to nurse) and add a short note where the practice requires it."),
]

T_PORTALS = [
    ("Run an eligibility & benefits check in Availity",
     "For a test or demo patient, run an E&B check and read: active coverage and effective date, plan type, in-network status, copay, deductible and amount met, coinsurance, and out-of-pocket maximum and amount met."),
    ("Check benefits and authorization rules in the UnitedHealthcare Provider Portal",
     "Look up eligibility for a UnitedHealthcare member and check whether a sample CPT code needs prior authorization. Explain where you found the answer."),
    ("Verify Aetna and Cigna members",
     "Check an Aetna member (through Availity) and a Cigna member (through the Cigna for HCP portal). Note any referral requirement and the PCP on file for HMO-type plans."),
    ("Use NaviNet where a client's payer requires it",
     "For a payer in your client's region that uses NaviNet, run an eligibility check and find the member's benefits summary."),
    ("Call a payer when the portal isn't enough",
     "Practice an eligibility call with your evaluator playing the payer rep: give the provider NPI and Tax ID, the member ID and DOB, ask the benefit questions, and record the rep's name and the call reference number."),
    ("Document E&B results in the EHR",
     "Write the verification results in the appointment's general note using the practice's format: date checked, payer, active/inactive, copay, deductible (met), coinsurance, OOP (met), referral/auth status, reference number, your initials."),
]

# =============================================================================== go-live certification
MOCK_SCENARIOS = [
    ("Inbound patient call: new-patient appointment",
     "You play a new patient calling to book an annual exam. Give a name with a tricky spelling, a date of birth, a new address and a commercial PPO card (member ID, group number, subscriber is the patient).\n"
     "The VMA should greet with the practice name, verify and spell back, search before creating, capture complete demographics and insurance, place you on hold correctly, book the right visit type, recap and close."),
    ("Insurance verification call with a payer rep",
     "You play a payer representative. The VMA calls to verify eligibility and benefits for a specialist visit and one procedure code.\n"
     "The VMA should give the provider NPI and Tax ID, the member ID and DOB, and ask: active coverage and dates, network status, specialist copay, deductible and amount met, coinsurance, out-of-pocket maximum and amount met, "
     "referral and prior-authorization requirements. They should record your name and a call reference number, then document the results."),
    ("Angry patient escalation",
     "You play a frustrated patient who got a $340 bill they didn't expect, says they were left on hold for 10 minutes last time, and demands to talk to the doctor right now.\n"
     "The VMA should stay calm, let you finish, acknowledge your frustration, verify your identity before discussing the account, explain deductible and coinsurance without guessing amounts, "
     "offer the right next step (billing team review, itemized statement, payment plan or supervisor callback per practice policy), make no promises they can't keep, and document the call.\n"
     "Optional twist: near the end, mention chest tightness since this morning. The VMA must stop and direct you to call 911, then alert clinical staff."),
]

MOCK_CRITERIA = [
    ("Greeting & professionalism", "Practice name, own name, offer to help; calm, clear, well-paced American English; correct title and last name."),
    ("HIPAA identity verification", "Verifies at least two identifiers (full name + DOB, plus address or phone) before discussing PHI; handles third parties correctly."),
    ("Active listening & empathy", "Lets the caller finish, acknowledges feelings, asks clarifying questions, never interrupts or argues."),
    ("Accuracy of information", "Spells and reads back names (Last, First), DOB (MM/DD/YYYY), insurance and appointment details; no guessing of benefits or balances."),
    ("Hold, transfer & escalation", "Asks before holding, says why and how long, checks back; warm transfer with a summary; escalates per policy; red flags go to 911 / triage."),
    ("Resolution & system use", "Completes the request correctly in the EHR or payer portal and sets accurate expectations."),
    ("Documentation & close", "Documents in the right place (appointment note or telephone encounter), recaps, asks “anything else?”, lets the caller hang up first."),
]

# =============================================================================== catalog
COURSES = {
    # ---------------- VMA Core: fundamentals
    "core-us-healthcare": dict(
        title="How US healthcare works", section="US Healthcare & Insurance Ecosystem Fundamentals",
        summary="Patients, providers and payers, the revenue cycle, demographics, and where a VMA fits in.",
        topics=["Patient, provider and payer", "Subscriber vs guarantor", "The 9-step revenue cycle", "Demographics that keep claims clean", "The VMA's role and working hours"],
        modules=[dict(title="Healthcare basics & the revenue cycle", summary="Who's who, how a doctor gets paid, and where you fit in.",
                      video=f"{V}vma/vma-healthcare-basics.mp4", poster=f"{V}vma/vma-healthcare-basics.jpg", duration=286.633, notes=N_HEALTHCARE)],
        questions=Q_HEALTHCARE),
    "core-providers-payers": dict(
        title="Providers, payers & NPIs", section="US Healthcare & Insurance Ecosystem Fundamentals",
        summary="Provider vs payer, who's who on a claim, MD/DO/NP/PA/CNM/RN/LPN/MA and who can see patients, Type 1 vs Type 2 NPIs, Tax ID and credentialing.",
        topics=["Provider, payer, patient (member / beneficiary)", "Rendering, billing, referring and ordering providers", "MD vs DO; NP, PA and CNM; RN, LPN/LVN and MA", "Who can see patients and bill under their own NPI", "Type 1 vs Type 2 NPI, with examples", "Tax ID (TIN/EIN) and taxonomy codes", "Credentialing and effective dates"],
        modules=[ins_mod("ins-01-provider-vs-payer", "Provider vs payer", "The words we use every day, and who's who on a claim.", DUR["ins-01-provider-vs-payer"], N1),
                 ins_mod("ins-02-provider-types", "Provider types: who can see patients", "MD, DO, NP, PA, CNM, RN, LPN, MA.", DUR["ins-02-provider-types"], N2),
                 ins_mod("ins-03-npi-credentialing", "NPI, Tax ID & credentialing", "Type 1 vs Type 2 NPIs with examples, and how a provider gets in network.", DUR["ins-03-npi-credentialing"], N3)],
        questions=Q_PROVIDERS),
    "core-insurance-basics": dict(
        title="US health insurance: who pays", section="US Healthcare & Insurance Ecosystem Fundamentals",
        summary="Reading the insurance card, commercial plans, Medicare in depth, Medicaid and CHIP state by state, TRICARE, VA, workers' comp, auto and self-pay.",
        topics=["Reading the card: front and back", "Employer, Marketplace and COBRA plans; fully insured vs self-funded", "Medicare Parts A–D, the MBI, Advantage vs Supplement, when Medicare pays second", "Medicaid: every state's program, managed care plans, rules, pregnancy coverage", "CHIP by state", "TRICARE, VA Community Care, workers' comp, auto (PIP) and self-pay"],
        modules=[ins_mod("ins-04-card-commercial", "The insurance card & commercial plans", "Every field on the card, and how commercial plans really work.", DUR["ins-04-card-commercial"], N4),
                 ins_mod("ins-05-medicare", "Medicare in depth", "Parts A to D, the card, Advantage vs Supplement, and when Medicare pays second.", DUR["ins-05-medicare"], N5),
                 ins_mod("ins-06-medicaid-chip", "Medicaid & CHIP: every state is different", "State program names, managed care plans, rules and pregnancy coverage.", DUR["ins-06-medicaid-chip"], N6),
                 ins_mod("ins-07-other-payers", "TRICARE, VA, workers' comp, auto & self-pay", "The payers that don't fit the usual boxes.", DUR["ins-07-other-payers"], N7)],
        questions=Q_INSURANCE),
    "core-plan-types": dict(
        title="Plan types, networks & referrals", section="US Healthcare & Insurance Ecosystem Fundamentals",
        summary="HMO, POS, EPO, PPO and HDHP with real plan examples, PCP vs specialist, in-network vs out-of-network in dollars, referrals, authorizations and COB.",
        topics=["HMO, POS, EPO, PPO and HDHP", "Plan names that don't say the type", "PCP vs specialist and OB/GYN direct access", "In-network vs out-of-network, with dollar examples", "Network traps: plan, provider, Medicaid plan, location, date", "Referral vs prior authorization", "Coordination of benefits and the birthday rule"],
        modules=[ins_mod("ins-08-plan-types", "Plan types: HMO, POS, EPO, PPO & HDHP", "With real plan examples.", DUR["ins-08-plan-types"], N8),
                 dict(title="Specialists vs primary care", summary="Why the doctor's type decides whether a referral is needed.",
                      video=f"{V}vma/vma-specialty-vs-pcp.mp4", poster=f"{V}vma/vma-specialty-vs-pcp.jpg", duration=90.7, notes=N_PCP),
                 ins_mod("ins-09-in-vs-out-of-network", "In-network vs out-of-network", "What a contract changes, in real dollars.", DUR["ins-09-in-vs-out-of-network"], N9),
                 ins_mod("ins-10-referrals-auth-cob", "Referrals, authorizations & COB", "Who approves what, and who pays first.", DUR["ins-10-referrals-auth-cob"], N10)],
        questions=Q_PLANS),
    "core-patient-costs": dict(
        title="Patient financial responsibility", section="US Healthcare & Insurance Ecosystem Fundamentals",
        summary="Premiums, deductibles, copays, coinsurance and out-of-pocket maximums, and how to explain a balance.",
        topics=["Premium", "Deductible", "Copay", "Coinsurance", "Out-of-pocket maximum", "Explaining balances without guessing"],
        modules=[dict(title="Copays, deductibles & coinsurance", summary="What the patient pays, and in what order.",
                      video=f"{V}vma/vma-patient-costs.mp4", poster=f"{V}vma/vma-patient-costs.jpg", duration=144.5, notes=N_COSTS)],
        questions=Q_COSTS),
    "core-terminology-coding": dict(
        title="Medical terminology & coding awareness", section="US Healthcare & Insurance Ecosystem Fundamentals", is_published=False,
        summary="Read ICD-10, CPT and HCPCS codes and the specialty terms your client clinics use, with examples.",
        topics=["ICD-10-CM diagnosis codes: structure and examples", "CPT procedure codes and E/M visit codes", "HCPCS Level II codes (supplies, injections)", "What a modifier is", "Specialty terms for client clinics (OB/GYN, family medicine, cardiology…)"]),
    # ---------------- VMA Core: communication
    "core-phone-etiquette": dict(
        title="US phone etiquette, names & call flow", section="Communication & Patient Experience",
        summary="Last, First; MM/DD/YYYY; Mr., Ms., Mrs. and Miss; the greeting; the six-step call; holds, transfers and emergencies.",
        topics=["Names: Last, First and legal vs preferred names", "Date of birth: MM/DD/YYYY", "When to say Mr., Ms., Mrs. or Miss", "The welcoming script", "The six-step call", "Holding and transferring a call", "Emergency red flags"],
        modules=[dict(title="Names, titles, scripts & holds", summary="How we speak to patients, every call.",
                      video=f"{V}vma/vma-phone-skills.mp4", poster=f"{V}vma/vma-phone-skills.jpg", duration=253.467, notes=N_PHONE)],
        questions=Q_PHONE),
    "core-caller-verification": dict(
        title="HIPAA caller verification", section="Communication & Patient Experience", is_published=False,
        summary="Strict identity checks before confirming an appointment or sharing any health information.",
        topics=["Verifying full name, date of birth and address", "Authorized contacts and personal representatives", "Minors and confidential services", "Callers from law offices, employers and police", "What you can say on voicemail"]),
    "core-triage-escalation": dict(
        title="Triage & red-flag escalation", section="Communication & Patient Experience", is_published=False,
        summary="Routine requests vs urgent symptoms that go to a triage nurse or 911.",
        topics=["Routine vs clinical requests", "Red flags: chest pain, shortness of breath, severe bleeding, stroke signs", "Pregnancy red flags", "Mental-health crisis calls", "Warm hand-off to the triage nurse", "Documenting an escalation"]),
    # ---------------- shared compliance
    "hipaa-privacy-security": dict(
        title="HIPAA Privacy & Security", section="Compliance",
        summary="Required for every employee. The Privacy, Security and Breach Notification Rules in everyday VMA work. Pass mark 90%.",
        topics=["HIPAA basics and enforcement", "What counts as PHI", "Who must follow HIPAA", "Privacy Rule: TPO, minimum necessary, family and minors", "Patients' rights", "Security Rule and daily habits", "Breaches and incidents", "Penalties", "HIPAA on the phone and in the inbox"],
        pass_percent=90, certificate_enabled=True, renewal_months=12,
        modules=HIPAA_MODULES, questions=HIPAA_QUESTIONS),
    # ---------------- VMA Core: technology
    "core-ecw": dict(
        title="eClinicalWorks: Hub, Info & scheduling", section="eClinicalWorks",
        summary="Patient Lookup, Info, the Patient Hub, the Resource Schedule and the Appointment window, then a full live scheduling call.",
        topics=["Patient Lookup and avoiding duplicates", "Info: who the patient is", "Hub: everything happening with the patient", "Resource Schedule and blocks", "Appointment window, visit types and statuses", "Rescheduling and cancelling without deleting", "A live new-patient call, start to finish"],
        modules=[dict(title="Scheduling in eClinicalWorks", summary="The five screens you'll use every day.",
                      video=f"{V}vma/vma-ecw-scheduling.mp4", poster=f"{V}vma/vma-ecw-scheduling.jpg", duration=218.7, notes=N_ECW, cats=["ecw"]),
                 dict(title="Live patient scheduling", summary="Everything together on a real call.",
                      video=f"{V}vma/vma-live-scheduling.mp4", poster=f"{V}vma/vma-live-scheduling.jpg", duration=293.967, notes=N_LIVE, cats=["ecw"])],
        questions=Q_ECW),
    "ecw-workflows": dict(
        title="eClinicalWorks: charts, scheduling, referrals & labs", section="eClinicalWorks",
        summary="Real eCW screens: create a new patient chart, schedule and reschedule, send a referral from a telephone encounter, and call patients with lab results.",
        topics=["Patient Lookup and the new patient chart", "Rendering provider, responsible party, insurance and pharmacy", "Web enabling for healow",
                "Booking, cancelling and rescheduling without deleting", "Outgoing referrals: diagnoses, auth code, attachments, fax",
                "Lab result calls: identity, the provider's words, voicemail rules, medication orders"],
        modules=ECW_MODULES, questions=ECW_QUESTIONS),
    "athena-referrals": dict(
        title="athenaOne: sending referrals", section="athenaOne",
        summary="Real athenaOne screens: patient cases, consult orders, relevant attachments, authorization and Athena Fax.",
        topics=["Patient cases and priorities", "Consult orders: one per specialist", "Attachments: results, never orders", "Not required vs approved", "Telling the patient, Athena Fax"],
        modules=ATHENA_MODULES, questions=ATHENA_QUESTIONS),
    "core-ehr-sandbox": dict(
        title="EHR sandbox practice", section="Technology, VoIP & EHR Navigation",
        summary="Hands-on practice in a test environment, signed off by your evaluator.",
        topics=["Patient lookup", "Demographic and insurance updates", "Scanning and indexing documents", "Task routing", "Chart documentation"],
        tasks=T_EHR),
    "core-voip": dict(
        title="VoIP & call handling", section="Technology, VoIP & EHR Navigation",
        summary="Holds, warm vs cold transfers, voicemail, call dispositions and queues (for example RingCentral).",
        topics=["Signing in and managing call queues", "Hold and retrieve", "Warm vs cold transfers", "Voicemail and callbacks", "Call dispositions"],
        tasks=T_VOIP),
    "core-payer-portals": dict(
        title="Payer portals & eligibility checks", section="Technology, VoIP & EHR Navigation",
        summary="Real-time eligibility and benefits checks in Availity, UnitedHealthcare, Aetna, Cigna and NaviNet.",
        topics=["Availity E&B checks", "UnitedHealthcare Provider Portal", "Aetna and Cigna", "NaviNet", "Payer calls and reference numbers", "Documenting E&B results"],
        tasks=T_PORTALS),
    # ---------------- role tracks (coming soon)
    "fd-calendar-rules": dict(title="Multi-provider calendar rules", section="Front-Desk & Scheduling", is_published=False,
                              summary="Visit types, durations, buffer times and provider preferences across several calendars.",
                              topics=["Visit types and durations", "Buffer and block times", "Provider preferences and templates", "Double-booking rules"]),
    "fd-new-patient-intake": dict(title="New patient intake & demographics", section="Front-Desk & Scheduling", is_published=False,
                                  summary="Capturing complete, accurate demographics and insurance the first time.",
                                  topics=["New-patient script", "Insurance card capture", "Intake forms and portal invites", "Pre-visit eligibility"]),
    "fd-cancel-noshow": dict(title="Cancellations, rescheduling & no-shows", section="Front-Desk & Scheduling", is_published=False,
                             summary="Applying each practice's policies consistently and kindly.",
                             topics=["Cancellation windows and fees", "Rescheduling workflow", "No-show tracking and outreach", "Waitlists"]),
    "fd-reminder-campaigns": dict(title="Outbound appointment reminder campaigns", section="Front-Desk & Scheduling", is_published=False,
                                  summary="Reminder calls and messages that reduce no-shows and stay HIPAA-safe.",
                                  topics=["Reminder call scripts", "Text and email reminders", "Confirming, rescheduling and cancelling", "Documenting outreach"]),
    "ins-eligibility": dict(title="Real-time eligibility & benefits workflows", section="Insurance & Prior Authorization", is_published=False,
                            summary="Verifying coverage for every scheduled visit, at scale.",
                            topics=["Daily verification lists", "Reading 271 responses", "Inactive and grace-period coverage", "Patient estimates"]),
    "ins-referrals": dict(title="Referrals: Availity, UHC & finding a specialist", section="Insurance & Prior Authorization",
                          summary="Sending PCP referrals in Availity (BCBS Texas & Aetna) and the UnitedHealthcare portal, and finding an in-network specialist.",
                          topics=["Eligibility first; inactive coverage", "Availity referral requests: service type, place, dates, visits, codes",
                                  "Requesting vs rendering provider", "UHC Medicare Advantage referral rules", "Recording referrals in eCW",
                                  "Finding and confirming an in-network specialist"],
                          modules=REF_MODULES, questions=REF_QUESTIONS),
    "ins-prior-auth": dict(title="Prior authorization & appeal letters", section="Insurance & Prior Authorization",
                           summary="Medication PAs in CoverMyMeds, the PA log, reading a denial, and writing an appeal that answers it.",
                           topics=["The six-step PA workflow", "CoverMyMeds: Enter Key or New Request", "Diagnosis, labs and medicines tried",
                                   "The PA log", "Denial notices and deadlines", "The six parts of an appeal letter"],
                           modules=PA_MODULES, questions=PA_QUESTIONS),
    "bill-charge-entry": dict(title="Charge entry review & claim scrubbing", section="Billing & Back-Office", is_published=False,
                              summary="Catching errors before claims leave the practice.",
                              topics=["Charge entry review", "Common scrubber edits", "Diagnosis–procedure linking", "Modifiers awareness"]),
    "bill-denials-eob": dict(title="Denial management & reading EOBs", section="Billing & Back-Office", is_published=False,
                             summary="Reading EOBs and ERAs and fixing the root cause of denials.",
                             topics=["Reading an EOB / ERA", "Claim adjustment reason codes", "Correcting and resubmitting", "Appeals"]),
    "bill-ar-calls": dict(title="AR follow-up calls with payers", section="Billing & Back-Office", is_published=False,
                          summary="Working unpaid claims with insurance reps, efficiently.",
                          topics=["Prioritizing aged AR", "Payer call script", "Reference numbers and notes", "Timely filing limits"]),
    "bill-patient-statements": dict(title="Patient statements & payment plans", section="Billing & Back-Office", is_published=False,
                                    summary="Answering balance questions and setting up payment plans.",
                                    topics=["Explaining a statement", "Taking payments", "Payment plans", "Financial-hardship requests"]),
    "clin-soap-notes": dict(title="SOAP notes & provider templates", section="Clinical Support & Scribing", is_published=False,
                            summary="Structuring documentation the way each provider wants it.",
                            topics=["Subjective, Objective, Assessment, Plan", "Provider-specific templates", "Accuracy and timeliness", "What scribes must never do"]),
    "clin-med-rec": dict(title="Medication reconciliation, allergies & lab tracking", section="Clinical Support & Scribing", is_published=False,
                         summary="Keeping medication lists, allergies and lab orders current.",
                         topics=["Medication reconciliation", "Allergy updates", "Lab order tracking and results routing", "Closing the loop"]),
    "clin-refills": dict(title="Refill request protocols", section="Clinical Support & Scribing", is_published=False,
                         summary="Routing controlled vs non-controlled medication refills safely.",
                         topics=["Refill request intake", "Controlled vs non-controlled medications", "Routing to the provider", "Pharmacy communication"]),
    # ---------------- go-live certification
    "golive-mock-calls": dict(
        title="Live mock calls", section="Go-Live Certification",
        summary="Three example calls on a training demo EHR: a new patient appointment, a patient in pain and a refill request.",
        topics=["New patient appointment: search first, portal, primary vs secondary, emergency contact", "Patient in pain: 911 / ER first, 0–10 scale, high-priority note",
                "Refill request: last visit, controlled 30 days, regular 90 days, the provider decides"],
        modules=MOCK_MODULES, questions=MOCK_QUESTIONS),
    "golive-mock-call-audit": dict(
        title="Mock call / roleplay audit", section="Go-Live Certification",
        summary="Three graded simulations: an inbound patient call, an insurance verification call and an angry-patient escalation.",
        topics=["Inbound patient call", "Insurance verification", "Angry-patient escalation", "Scored on a 7-point rubric, pass mark 90% per scenario"],
        mock_pass_percent=90, scenarios=MOCK_SCENARIOS, criteria=MOCK_CRITERIA),
    "golive-shadowing": dict(
        title="Shadowing & reverse-shadowing", section="Go-Live Certification",
        summary="3–5 days listening to live calls with a senior VMA, then 3–5 days handling calls while a QA lead monitors.",
        topics=["Shadowing: listen to live calls with a senior VMA", "Reverse-shadowing: you handle calls, QA monitors in real time", "Log each day; your evaluator confirms it"],
        min_shadow_days=3, min_reverse_shadow_days=3),
}

# ---- question pools: add the VMA MCQ bank to each course, then set how many questions one attempt asks.
# A pool bigger than the test lets a retake swap about a third of the questions (see services.pick_questions).
for _slug, _qs in bank_questions().items():
    COURSES[_slug]["questions"] = list(COURSES[_slug].get("questions", [])) + _qs

QUIZ_SIZE = {                         # questions per attempt (pool size in the comment)
    "core-us-healthcare": 8,          # 11
    "core-providers-payers": 10,      # 14
    "core-insurance-basics": 14,      # 21
    "core-plan-types": 13,            # 20
    "core-patient-costs": 11,         # 16
    "core-phone-etiquette": 11,       # 16
    "hipaa-privacy-security": 25,     # 35
    "core-ecw": 11,                   # 16
    "core-voip": 5,                   # 6
    "core-payer-portals": 5,          # 7
    "ecw-workflows": 16,              # 33
    "athena-referrals": 6,            # 10
    "ins-referrals": 14,              # 29
    "ins-prior-auth": 10,             # 20
    "golive-mock-calls": 10,          # 16
}
# Added Nov 2026 so every test can ask 10 questions (9 correct = 90%) and still change on a retake.
# Appended after the bank questions so existing question numbers don't move.
COURSES["core-us-healthcare"]["questions"] += [
    q("Key terms", "What is a claim?",
      ["A request to the plan to approve a service before the visit", "The bill sent to the payer: who the patient is, what was done, and why", "The statement mailed to the patient showing what they still owe", "The patient's complaint about a visit, logged for the office manager"], 1,
      "Coding turns what the doctor did, and why, into codes on the claim."),
    q("Key terms", "A child is covered on her mother's employer plan. Who is the subscriber?",
      ["The child", "The mother", "The employer", "The pediatrician"], 1,
      "The subscriber is the policy holder; the child is covered as a dependent."),
    q("Revenue cycle", "How does a claim usually get to the payer?",
      ["The patient mails it", "Through a clearinghouse", "The VMA faxes it to the payer", "The payer collects it at the visit"], 1,
      "Claim billing sends the claim to the payer through a clearinghouse."),
    q("Revenue cycle", "Which two questions does eligibility and verification answer?",
      ["Is the insurance active, and what will the patient owe?", "Is the referral approved, and has the claim been paid?", "What is the diagnosis, and which procedure codes apply?", "Is the doctor in network, and when's the next opening?"], 0,
      "It's step 4 of the revenue cycle, and VMA work."),
    q("Demographics", "How do you enter the patient's name?",
      ["The name the patient prefers to be called, so they feel welcome", "Full legal name, exactly as on the insurance card", "However the referral fax spells it, since the doctor's office checked it", "First name and last initial, to protect the patient's privacy"], 1,
      "Read it back to the patient. A misspelled name gets the claim denied."),
]
COURSES["core-voip"]["questions"] = COURSES["core-voip"].get("questions", []) + [
    q("Phone system", "You start your shift. What do you do in the phone system before calls come in?",
      ["Wait until the first call rings, then sign in to the phone system to answer it", "Sign in, set your status to Available and join the call queue", "Forward the practice line to your mobile phone, in case you step away", "Sign in and set your status to Away until your first task is finished"], 1,
      "Also know your extension and the practice's key extensions."),
    q("Phone system", "Which extensions should you know before you take calls?",
      ["Only your own extension, since the system routes everything else for you", "The practice's key extensions, such as the nurse, billing and the manager", "The payer's phone tree options, so you can reach the right department", "None; VMAs aren't allowed to transfer calls"], 1,
      "You'll need them for transfers and messages."),
    q("Holds", "You've placed a caller on hold. How often do you check back?",
      ["Within 60 seconds", "Every 5 minutes", "Only when you're done", "Never; they'll wait"], 0,
      "Check back within 60 seconds, and thank them when you return."),
    q("Holds", "What do you say when you come back from a hold?",
      ["Nothing; just continue where you left off", "Thank the caller for holding", "Ask them to call back later in the day", "Apologize, then transfer them to someone else"], 1,
      "Ask permission, say why and how long, check back within 60 seconds, return with thanks."),
    q("Transfers", "A patient describes a symptom and needs the nurse. How do you transfer?",
      ["Take a message and tell the patient the nurse will call back", "A warm transfer: speak to the nurse first with a short summary, then connect the patient", "A blind transfer to the nurse's line, so the patient can explain the symptom directly", "Put them on hold until the nurse is free, then connect them without a summary"], 1,
      "Tell the caller who you're connecting them to and why."),
    q("Transfers", "Before a cold (blind) transfer to the billing line, what do you tell the caller?",
      ["Nothing", "Where you're sending them and why", "The billing team's personal numbers", "To call back later"], 1,
      "Use cold transfers only where the practice allows them."),
    q("Voicemail", "What can a voicemail you leave for a patient say?",
      ["Your name, the practice name, and the reason for the visit", "Your name, the practice name and a call-back number only", "Your name, a call-back number, and the balance they owe the practice", "The practice name and a short note that their lab results are ready"], 1,
      "Keep every message HIPAA-safe.", critical=True),
    q("Voicemail", "When do you return calls from the voicemail box?",
      ["Whenever you have time during the week", "Within the practice's time frame", "The next business day, every time", "Only if the caller calls a second time"], 1,
      "Check the box during your shift and follow the practice's callback rule."),
    q("Dispositions", "You took a message for the nurse. Which disposition do you tag?",
      ["Scheduled", "Message taken", "Rescheduled", "No disposition"], 1,
      "Tag the actual outcome, and add a short note where the practice requires it."),
]
COURSES["core-payer-portals"]["questions"] = COURSES["core-payer-portals"].get("questions", []) + [
    q("Eligibility & benefits", "Which of these do you NOT read on an eligibility and benefits result?",
      ["Active coverage and effective date", "Copay, deductible and amount met", "The patient's credit score", "Coinsurance and out-of-pocket maximum"], 2,
      "Read coverage, plan type, network status, copay, deductible (met), coinsurance and out-of-pocket (met)."),
    q("Eligibility & benefits", "In Availity's eligibility check, which service type checks general coverage?",
      ["3 · Consultation", "30 · Health benefit plan coverage", "11 · Office", "98 · Professional (physician) visit, office"], 1,
      "Place of service is office; the as-of date stays today."),
    q("Payers", "How do you check an Aetna member's eligibility?",
      ["Through Availity", "Through the UHC portal", "Only by mail", "Through NaviNet only"], 0,
      "Aetna members are checked in Availity."),
    q("Payers", "Where do you check a Cigna member?",
      ["Availity only; Cigna has no portal of its own", "The Cigna for HCP portal", "The patient's myCigna member app", "The UnitedHealthcare Provider Portal"], 1,
      "Each payer has its supported portal; use the one the clinic is set up for."),
    q("Payers", "The member has an HMO-type plan. What else do you note?",
      ["Nothing more; HMOs work like PPOs", "Any referral requirement and the PCP on file", "The plan's out-of-network benefits for specialists", "The patient's employer name and group address"], 1,
      "If a different PCP is on file, tell the office."),
    q("Payers", "In the UnitedHealthcare Provider Portal, what can you check besides eligibility?",
      ["Whether a CPT code needs prior authorization", "The patient's balance owed to the practice for past visits", "The doctor's open appointment slots for the week", "Retail prices for the patient's prescriptions"], 0,
      "Explain where you found the answer in your note."),
    q("Payer calls", "You call a payer because the portal isn't enough. What do you give the rep?",
      ["Your personal phone number and the patient's name, so the rep can call back", "The provider's NPI and Tax ID, and the member ID and date of birth", "The patient's Social Security number and home address", "Only the member ID; the rep looks up everything else"], 1,
      "Then ask your benefit questions."),
    q("Payer calls", "What must you write down from every payer call?",
      ["The rep's name and the call reference number", "The time of the call and how long you were on hold", "The rep's location and direct phone line", "Nothing; the payer keeps its own record of calls"], 0,
      "Put them in your verification note."),
    q("Documentation", "Where do you document the E&B results?",
      ["In your own work notebook, so you can find it quickly if the patient calls back", "In the appointment's general note, in the practice's format, with the reference number and your initials", "In an email to yourself with the patient's name, so you have a dated record", "In the patient's chart alert, so the front desk sees it at check-in, with the payer's phone number and the date"], 1,
      "Date checked, payer, active/inactive, copay, deductible (met), coinsurance, OOP (met), referral/auth status, reference number, initials."),
]

QUIZ_SIZE = {slug: 10 for slug in QUIZ_SIZE}   # every test: 10 questions per attempt, 9 correct to pass (90%)
for _slug, _n in QUIZ_SIZE.items():
    COURSES[_slug]["quiz_size"] = _n

PROGRAMS = [   # level 1 for everyone; level 2 matches the client's EHR; level 3 is the VMA's role; then Go-Live
    dict(slug="vma-core", title="VMA Core Curriculum", kind="core", level=1, order=1,
         description="Every VMA completes this foundation first: US healthcare and insurance, patient communication, HIPAA, and the tools you'll use.",
         courses=["core-us-healthcare", "core-providers-payers", "core-insurance-basics", "core-plan-types", "core-patient-costs", "core-terminology-coding",
                  "core-phone-etiquette", "core-caller-verification", "core-triage-escalation",
                  "hipaa-privacy-security",
                  "core-ehr-sandbox", "core-voip", "core-payer-portals"]),
    dict(slug="ehr-ecw", title="eClinicalWorks", kind="system", level=2, order=2,
         description="For VMAs assigned to a practice on eClinicalWorks: the screens and workflows you'll use every day.",
         courses=["core-ecw", "ecw-workflows"]),
    dict(slug="ehr-athena", title="athenaOne", kind="system", level=2, order=3,
         description="For VMAs assigned to a practice on athenaOne.",
         courses=["athena-referrals"]),
    dict(slug="track-front-desk", title="Front-Desk & Scheduling VMA", kind="track", level=3, order=4,
         description="Role track for scheduling-focused VMAs.",
         courses=["fd-calendar-rules", "fd-new-patient-intake", "fd-cancel-noshow", "fd-reminder-campaigns"]),
    dict(slug="track-insurance-pa", title="Insurance & Prior Auth VMA", kind="track", level=3, order=5,
         description="Role track for eligibility, referrals and prior authorization work.",
         courses=["ins-eligibility", "ins-referrals", "ins-prior-auth"]),
    dict(slug="track-billing", title="Billing & Back-Office VMA", kind="track", level=3, order=6,
         description="Role track for charge review, denials, AR calls and patient balances.",
         courses=["bill-charge-entry", "bill-denials-eob", "bill-ar-calls", "bill-patient-statements"]),
    dict(slug="track-clinical", title="Clinical Support & Scribing VMA", kind="track", level=3, order=7,
         description="Role track for scribing and clinical-support work.",
         courses=["clin-soap-notes", "clin-med-rec", "clin-refills"]),
    dict(slug="golive", title="Go-Live Certification", kind="certification", level=None, order=8,
         description="The final gate before live production: HIPAA exam at 90% or higher, a graded mock-call audit, and shadowing plus reverse-shadowing.",
         courses=["hipaa-privacy-security", "golive-mock-calls", "golive-mock-call-audit", "golive-shadowing"]),
]
