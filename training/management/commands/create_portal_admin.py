"""Create (or promote) a portal admin who signs in with their email."""
import secrets

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError

from training.models import Profile


class Command(BaseCommand):
    help = "Create a portal admin. Example: python manage.py create_portal_admin --email ceo@billingfreedom.com --name \"Jane Doe\""

    def add_arguments(self, parser):
        parser.add_argument("--email", required=True)
        parser.add_argument("--name", default="")
        parser.add_argument("--password", help="Optional. If left out, a temporary password is generated and shown once.")
        parser.add_argument("--evaluator", action="store_true", help="Also let this person grade mock calls and sign off tasks.")

    def handle(self, *args, **o):
        User = get_user_model()
        email = o["email"].strip().lower()
        if "@" not in email:
            raise CommandError("Enter a valid email address.")
        pw = o["password"] or ("BF-" + secrets.token_urlsafe(9))
        user = User.objects.filter(email__iexact=email).first()
        created = user is None
        if created:
            user = User.objects.create_user(username=email, email=email, password=pw)
        else:
            user.set_password(pw)
        user.is_staff = True
        user.is_superuser = True
        user.is_active = True
        user.save()
        prof, _ = Profile.objects.get_or_create(user=user)
        if o["name"]:
            prof.full_name = " ".join(o["name"].split())
        prof.is_evaluator = prof.is_evaluator or o["evaluator"]
        prof.must_change_password = not bool(o["password"])
        prof.save()
        self.stdout.write(self.style.SUCCESS(f"{'Created' if created else 'Updated'} admin {email}"))
        if not o["password"]:
            self.stdout.write(f"Temporary password (shown once): {pw}\nThey'll choose their own password at first sign-in.")
