# BillingFreedom® Academy

The BillingFreedom® Academy, our employee training site at **training.billingfreedom.com**. Employees sign in with the
company email you give them, set their own password, fill in their profile (name, phone, address), sign the Academy
confidentiality agreement, then work through the programs assigned to them, level by level.
Admins see every employee's progress, quiz scores and certificates, and evaluators sign off hands-on work.

| Who | What they can do |
|---|---|
| **Employee** | Watch training videos (no skipping ahead, normal speed only), rewatch any of their videos in the **Video library** (filter by system: eClinicalWorks, athenaOne, Availity, UnitedHealthcare, CoverMyMeds), take tests (graded on the server, drawn from a larger question set so retakes differ), mark hands-on tasks done, log shadowing days, download certificates (PDF or image, with name, date and time stamp). |
| **Evaluator** (QA lead / senior VMA) | Sign off hands-on tasks, confirm shadowing days, grade mock calls on a 7-point rubric, for the employees assigned to them. |
| **Admin** | Add employees (the Academy makes a temporary password; no email is sent), assign programs and due dates, see the results dashboard, export results to CSV, reset passwords, clear people for live production. |

No patient information (PHI) is stored in the Academy.

**Keeping training private** (details under *Content protection* below): videos are never public files; each employee's
name and email are shown faintly across every page and move over the video; copying, right-click, saving and printing are
blocked; the page covers itself and the video pauses when the window loses focus (as when a screenshot or recording tool
opens); every employee signs a confidentiality agreement once; and, when you list the company computers' addresses,
training opens only on those computers.

## What's loaded

`python manage.py seed_trainings` loads the curriculum (from `training/management/commands/content/curriculum.py`
and, for the real-screen workflow videos, `content/academy.py`). Programs are organised in levels:

| Level | Program | Courses |
|---|---|---|
| **1 · everyone** | **VMA Core Curriculum** | How US healthcare works · Providers, payers & NPIs (3 videos) · US health insurance: who pays (4 videos: card & commercial, Medicare, Medicaid & CHIP by state, TRICARE/VA/workers' comp/auto/self-pay) · Plan types, networks & referrals (4 videos, incl. in- vs out-of-network in dollars, referrals, authorizations, COB) · Patient financial responsibility · US phone etiquette, names & call flow · **HIPAA Privacy & Security** (9 videos, certificate, renews yearly) · EHR sandbox practice · VoIP & call handling · Payer portals & eligibility checks · *coming soon:* Medical terminology & coding, HIPAA caller verification, Triage & red-flag escalation |
| **2 · the client's EHR** | **eClinicalWorks** | eClinicalWorks: Hub, Info & scheduling (2 videos) · eClinicalWorks: charts, scheduling, referrals & labs (4 real-screen videos: new patient chart, scheduling/cancelling/rescheduling, sending a referral, lab result calls) |
| **2 · the client's EHR** | **athenaOne** | athenaOne: sending referrals (1 real-screen video) |
| **3 · role** | **Insurance & Prior Auth VMA** | Referrals: Availity, UHC & finding a specialist (3 videos) · Prior authorization & appeal letters (1 video) · *coming soon:* Real-time eligibility & benefits workflows |
| **3 · role** | **Front-Desk & Scheduling VMA** · **Billing & Back-Office VMA** · **Clinical Support & Scribing VMA** | coming soon |
| **Final step** | **Go-Live Certification** | HIPAA (≥ 90%) · Mock call / roleplay audit (3 scenarios, ≥ 90% each) · Shadowing (3 days) & reverse-shadowing (3 days) |

**Every test asks 10 questions and needs 9 correct (90%).** The questions come from a larger set for each course (14 to 35 questions), so a retake is never the same test. Mock calls pass at 90% too.

Assign Level 1 to every new VMA, the Level 2 program that matches the client practice's EHR, the Level 3 track for
their role, and Go-Live Certification.

**Systems.** Every video is tagged with the systems it shows (eClinicalWorks, athenaOne, Availity, UnitedHealthcare,
CoverMyMeds). The tags show on course cards and video pages, and the **Video library** lets employees filter by system
or search, so they can rewatch the right video while they work. Add or rename systems under *Categories* in the content
admin, and tick them on each video.

"Coming soon" courses show their outline to employees and switch on automatically for everyone already assigned
the program once they're published (tick **Is published** in the content admin after adding the videos and questions).

A course is complete when every part it contains is complete: all videos watched, quiz passed, tasks signed off,
mock calls passed, shadowing days confirmed. An employee is **ready to go live** when every course in Go-Live
Certification is complete; an admin then clicks **Clear for live production** on their page.

---

## Install on the server (about 30 minutes)

These steps are for whoever manages the AWS server that runs billingfreedom.com (Ubuntu with nginx).
The Academy runs alongside the main site without touching it.

### 1. DNS: add the subdomain in AWS Route 53

billingfreedom.com's DNS is hosted in **AWS Route 53** (its nameservers are `awsdns`), so the record must be added
there. A record added in Namecheap has no effect. As of November 15, 2026, `training.billingfreedom.com` does not resolve yet.

Route 53 → Hosted zones → billingfreedom.com → **Create record**:
- Record name: `training`
- Type: `A`
- Value: the server's public IP (billingfreedom.com currently points to `18.188.23.204`)
- TTL: 300

Make sure that IP is an **Elastic IP** (EC2 → Elastic IPs). A plain public IP changes if the instance is stopped.

### 2. Install the app

```bash
sudo apt update
sudo apt install -y python3-venv python3-pip certbot python3-certbot-nginx unzip

sudo adduser --system --group --home /srv/bf-training bftraining
sudo mkdir -p /srv/bf-training/{app,data,media,staticfiles,backups}

# copy bf-training-portal.zip to the server, then:
sudo unzip bf-training-portal.zip -d /tmp/bfp && sudo cp -r /tmp/bfp/bf-training-portal/. /srv/bf-training/app/
sudo chown -R bftraining:www-data /srv/bf-training

sudo -u bftraining python3 -m venv /srv/bf-training/venv
sudo -u bftraining /srv/bf-training/venv/bin/pip install -r /srv/bf-training/app/requirements.txt
```

### 3. Settings

```bash
cd /srv/bf-training/app
sudo -u bftraining cp .env.example .env
python3 -c "import secrets; print(secrets.token_urlsafe(50))"     # copy the output
sudo -u bftraining nano .env        # paste it as DJANGO_SECRET_KEY=...
sudo chmod 600 .env
```

The defaults in `.env.example` are ready for this server: SQLite database in `/srv/bf-training/data`
(no database server needed), time zone Asia/Karachi (used only where the employee's own time zone is unknown).
To use PostgreSQL instead, fill in the `DB_*` lines.

For the company-PC lock, put the company computers' public IP address(es) in `TRAINING_ALLOWED_IPS`
(see *Content protection*). It can be added later; leave it empty until you have the addresses.

### 4. Database, content, first admin

```bash
cd /srv/bf-training/app
PY=/srv/bf-training/venv/bin/python
sudo -u bftraining $PY manage.py migrate
sudo -u bftraining $PY manage.py createcachetable
sudo -u bftraining $PY manage.py collectstatic --noinput
sudo -u bftraining $PY manage.py seed_trainings
sudo -u bftraining $PY manage.py create_portal_admin --email you@billingfreedom.com --name "Your Name" --evaluator
```

The last command prints a temporary password. Sign in with it; you'll choose your own password and fill in your profile.

### 5. Start it

```bash
sudo cp deploy/bf-training.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now bf-training
sudo systemctl status bf-training           # should say "active (running)"

sudo cp deploy/nginx-training.billingfreedom.com.conf /etc/nginx/sites-available/training.billingfreedom.com
sudo ln -s /etc/nginx/sites-available/training.billingfreedom.com /etc/nginx/sites-enabled/
#   (if this server keeps site configs in /etc/nginx/conf.d/ instead, copy it there as training.billingfreedom.com.conf)
sudo nginx -t && sudo systemctl reload nginx

sudo certbot --nginx -d training.billingfreedom.com      # HTTPS certificate + redirect, auto-renews
```

Open https://training.billingfreedom.com.

### 6. Nightly backup

```bash
sudo crontab -e
# add:
15 2 * * * /srv/bf-training/app/deploy/backup.sh
```

Keeps 30 days of database copies in `/srv/bf-training/backups`.

### Updating later

Copy the new files into `/srv/bf-training/app`, then `sudo bash /srv/bf-training/app/deploy/update.sh`.
It installs requirements, applies database changes, collects static files and restarts the app.
For a new curriculum release (for example the next batch of videos), run `sudo bash deploy/update.sh --content`:
it adds the new courses, videos and questions and keeps what you've published or unpublished. It does replace
edits made to those same courses in the content admin. Employees' progress, scores and certificates are always kept.

---

## Day-to-day

- **Add an employee:** Dashboard → *Add employee* → enter their company email, team, evaluator, programs (Level 1, the
  client's EHR at Level 2, their Level 3 role track, Go-Live) and due date →
  copy the login message and send it to them (WhatsApp, Teams, however you like).
- **Forgot password:** open the employee → *Reset password* → send them the new temporary one.
- **Someone leaves:** *Deactivate*. They can't sign in; their records stay.
- **Results:** the Dashboard shows every employee × program; open a person for course-by-course status, every quiz attempt
  (with the answers they gave), mock-call scores and certificates. *Export results (CSV)* opens in Excel.
- **Yearly HIPAA renewal:** certificates show a renewal date; use *Retrain* on the HIPAA row to reopen it (history is kept).
- **Evaluators** see *Sign-offs* in the menu with the employees assigned to them.

## Editing content

Sign in as the admin created with `create_portal_admin` and open **/django-admin/** (*Courses* page → *Open content admin*).
There you can edit course text, videos, notes, questions and answers, tasks, mock-call scenarios and the rubric.

To add a video: put the MP4 (and a .jpg cover image) in the app's private `protected/videos/` folder and run `update.sh`,
then set the module's *Video path* (for example `videos/my-video.mp4`), *Poster path* and *Duration seconds*. Or upload
it on the module directly (uploads are private too). Videos should be H.264 MP4 so every browser plays them.

**Test questions.** Each course has a question pool. *Quiz size* on the course sets how many questions one attempt asks
(0 = all). When the pool is bigger than the test, every attempt is a different random set, and a retake swaps about a
third of the questions for ones that weren't in the last attempt (never-seen ones first). Questions marked
*Safety-critical* that the trainee got wrong are always asked again. Keep each pool at least 1.5 times the quiz size.

The VMA MCQ bank (`training/management/commands/content/vma_question_bank.csv`, 120 questions) is loaded into the
courses listed in `content/question_bank.py`; its go-live section (VMA-115 to 120) isn't used because the Academy enforces
those rules itself. Questions for *coming soon* courses are loaded too and go live with those courses.

To change the agreement wording, edit `training/templates/training/inc/agreement_text.html`.

## Run it on a laptop

```bash
pip install -r requirements.txt
export DJANGO_DEBUG=true
python manage.py migrate && python manage.py createcachetable && python manage.py seed_trainings
python manage.py create_portal_admin --email you@example.com --name "Test Admin"
python manage.py runserver
```

Videos play and seek on the development server too (it serves byte ranges itself; in production nginx does).

## Security notes

- HTTPS only in production (secure cookies, HSTS on this subdomain only, clickjacking protection).
- Passwords are hashed; minimum 10 characters; employees must replace the temporary password at first sign-in.
- 5 failed sign-ins lock that email for 15 minutes. Sessions end after 8 hours or when the browser closes.
- Quiz answers are never sent to the browser before the employee answers; scoring happens on the server.
- Video watch time is checked on the server, so skipping ahead or faking progress doesn't count.

## Content protection

What the Academy does:

- **Private videos.** Videos and cover images are not in `/static/`. A video page gets a link that works only for that
  employee, only if they're enrolled in the course, and only for 8 hours. Opening the link in a browser tab (to save
  the file) is refused. In production Django checks the request and nginx sends the file (`X-Accel-Redirect`).
- **Name watermark.** The employee's name, email and the date are tiled faintly across every training page, and a
  clearer copy moves around on the video every few seconds, in full screen too. If the watermark is hidden or removed
  with browser tools, the video stops. Any screenshot, recording or phone photo shows who took it.
- **No copying.** Right-click, text selection, copy, drag, Save (Ctrl+S), Print (Ctrl+P) and view-source are blocked on
  training pages (typing in form fields still works). Printing shows a blank page.
- **Focus cover.** On video, test and result pages, the content is covered and the video pauses whenever the browser
  window loses focus, which is what happens when a screenshot or screen-recording tool opens. Print Screen also covers
  the page and clears the clipboard.
- **No skipping, normal speed.** Videos can't be skipped ahead or sped up; the server checks watch time too.
- **Confidentiality agreement.** After their profile, every employee signs it once by typing their full name. The
  employee page shows when and from which address they signed.
- **Company-PC lock.** Set `TRAINING_ALLOWED_IPS` in `.env` to the public IP address(es) of the company computers
  (ask whoever manages them; ranges like `203.0.113.0/28` work). Employees can then sign in and train only from those
  addresses; anywhere else they see "Training opens only on your company computer" with their address, so you can add
  it if it's genuine. Admins can sign in from anywhere. Leave it empty to turn the lock off. Restart after changing it.

A web page can't stop every screenshot. The block that works is on the company computers. Ask IT to set, through
Windows Group Policy or Intune:

1. Turn off Print Screen and the Snipping Tool / Snip & Sketch, and block screen-recording apps (OBS, Xbox Game Bar,
   ShareX, Loom and similar) and software installs.
2. In Chrome and Edge policy: `DeveloperToolsAvailability = 2` (browser tools off), block extension installs, and
   turn off printing (`PrintingEnabled = false`) if it isn't needed for work.
3. Block USB storage and personal cloud sync.
4. Keep phones away from the desk during training (house rule; nothing technical can stop a phone camera; the
   watermark makes such photos traceable).

If staff reach their company PC by remote desktop from their own computer, a screenshot can still be taken on their
own computer. The watermark covers that case, and the agreement makes it a policy breach.
