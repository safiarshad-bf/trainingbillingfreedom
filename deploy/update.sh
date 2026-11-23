#!/usr/bin/env bash
# Run after copying a new version of the app into /srv/bf-training/app (as root: sudo bash deploy/update.sh).
# Add --content to also load a new curriculum release (new courses/videos/questions). That overwrites edits made
# to the same courses in the content admin, so only use it when the release notes say so.
set -euo pipefail
APP=/srv/bf-training/app
VENV=/srv/bf-training/venv
cd "$APP"
sudo -u bftraining "$VENV/bin/pip" install -q -r requirements.txt
sudo -u bftraining "$VENV/bin/python" manage.py migrate --noinput
sudo -u bftraining "$VENV/bin/python" manage.py createcachetable
sudo -u bftraining "$VENV/bin/python" manage.py collectstatic --noinput -v 0
if [[ "${1:-}" == "--content" ]]; then
  sudo -u bftraining "$VENV/bin/python" manage.py seed_trainings --keep-published
fi
systemctl restart bf-training
echo "Updated and restarted."
