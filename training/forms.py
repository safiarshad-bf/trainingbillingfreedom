from django import forms
from django.contrib.auth import get_user_model

from .models import TEAMS, Profile, Program, ShadowLog

User = get_user_model()


def _person(u):
    prof = getattr(u, "profile", None)
    return f"{prof.full_name} · {u.email}" if prof and prof.full_name else u.email


class LoginForm(forms.Form):
    email = forms.EmailField(widget=forms.EmailInput(attrs={"autocomplete": "username", "autofocus": True}))
    password = forms.CharField(widget=forms.PasswordInput(attrs={"autocomplete": "current-password"}))


class ProfileForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ["full_name", "phone", "address", "city", "country", "personal_email"]
        labels = {"full_name": "Full name (as it should appear on certificates)", "personal_email": "Personal email (optional)"}
        widgets = {"full_name": forms.TextInput(attrs={"autocomplete": "name"}),
                   "phone": forms.TextInput(attrs={"autocomplete": "tel"}),
                   "address": forms.TextInput(attrs={"autocomplete": "street-address"}),
                   "city": forms.TextInput(attrs={"autocomplete": "address-level2"}),
                   "country": forms.TextInput(attrs={"autocomplete": "country-name"})}

    def __init__(self, *a, **kw):
        super().__init__(*a, **kw)
        for f in ["full_name", "phone", "address", "city", "country"]:
            self.fields[f].required = True

    def clean_full_name(self):
        name = " ".join(self.cleaned_data["full_name"].split())
        if len(name) < 3 or " " not in name:
            raise forms.ValidationError("Enter your first and last name.")
        return name


class AgreementForm(forms.Form):
    agree = forms.BooleanField(label="I have read this agreement and I agree to it.")
    signed_name = forms.CharField(max_length=120, label="Type your full name to sign",
                                  widget=forms.TextInput(attrs={"autocomplete": "off", "spellcheck": "false"}))

    def __init__(self, *a, full_name="", **kw):
        super().__init__(*a, **kw)
        self.full_name = full_name

    def clean_signed_name(self):
        name = " ".join(self.cleaned_data["signed_name"].split())
        if name.casefold() != " ".join(self.full_name.split()).casefold():
            raise forms.ValidationError(f"Type your full name exactly as it is on your profile: {self.full_name}")
        return name


class EmployeeForm(forms.Form):
    email = forms.EmailField(label="Company email (their login)")
    full_name = forms.CharField(max_length=120, required=False, help_text="Optional — the employee confirms it at first login.")
    team = forms.ChoiceField(choices=[("", "—")] + TEAMS, required=False)
    supervisor = forms.ModelChoiceField(queryset=User.objects.none(), required=False, label="Evaluator (QA lead / senior VMA)")
    programs = forms.ModelMultipleChoiceField(queryset=Program.objects.all(), required=False, widget=forms.CheckboxSelectMultiple,
                                              label="Assign programs")
    due_date = forms.DateField(required=False, widget=forms.DateInput(attrs={"type": "date"}))
    is_evaluator = forms.BooleanField(required=False, label="This person is an evaluator (can grade mock calls and sign off tasks)")
    is_admin = forms.BooleanField(required=False, label="Give admin access (can see everyone and add employees)")

    def __init__(self, *a, **kw):
        super().__init__(*a, **kw)
        self.fields["supervisor"].queryset = User.objects.filter(is_active=True, profile__is_evaluator=True).order_by("profile__full_name", "email")
        self.fields["supervisor"].label_from_instance = _person

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("An account with this email already exists.")
        return email


class EmployeeEditForm(forms.Form):
    full_name = forms.CharField(max_length=120, required=False)
    team = forms.ChoiceField(choices=[("", "—")] + TEAMS, required=False)
    supervisor = forms.ModelChoiceField(queryset=User.objects.none(), required=False, label="Evaluator")
    is_evaluator = forms.BooleanField(required=False, label="Evaluator")
    admin_notes = forms.CharField(widget=forms.Textarea(attrs={"rows": 3}), required=False, label="Private admin notes")

    def __init__(self, *a, **kw):
        super().__init__(*a, **kw)
        self.fields["supervisor"].queryset = User.objects.filter(is_active=True, profile__is_evaluator=True).order_by("profile__full_name", "email")
        self.fields["supervisor"].label_from_instance = _person


class AssignForm(forms.Form):
    program = forms.ModelChoiceField(queryset=Program.objects.all())
    due_date = forms.DateField(required=False, widget=forms.DateInput(attrs={"type": "date"}))
    users = forms.ModelMultipleChoiceField(queryset=User.objects.none(), widget=forms.CheckboxSelectMultiple, label="Employees")

    def __init__(self, *a, **kw):
        super().__init__(*a, **kw)
        self.fields["users"].queryset = User.objects.filter(is_active=True).order_by("profile__full_name", "email")
        self.fields["users"].label_from_instance = _person


class ShadowLogForm(forms.ModelForm):
    class Meta:
        model = ShadowLog
        fields = ["date", "phase", "hours", "mentor_name", "notes"]
        widgets = {"date": forms.DateInput(attrs={"type": "date"}), "notes": forms.Textarea(attrs={"rows": 2})}


def mock_call_form(criteria, data=None):
    """Build a rubric form: one 0..max field per criterion + comments."""
    fields = {}
    for c in criteria:
        fields[f"c{c.id}"] = forms.TypedChoiceField(
            label=c.title, help_text=c.description, coerce=int,
            choices=[(i, str(i)) for i in range(c.max_points, -1, -1)], widget=forms.RadioSelect)
    fields["comments"] = forms.CharField(widget=forms.Textarea(attrs={"rows": 3}), required=False, label="Coaching notes for the employee")
    Form = type("MockCallForm", (forms.Form,), fields)
    return Form(data)
