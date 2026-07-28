from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm

from .models import User

BOOTSTRAP_INPUT = "form-control"
BOOTSTRAP_SELECT = "form-select"


class ArabicLoginForm(AuthenticationForm):
    username = forms.CharField(
        label="اسم المستخدم",
        widget=forms.TextInput(attrs={"class": BOOTSTRAP_INPUT, "autofocus": True}),
    )
    password = forms.CharField(
        label="كلمة المرور",
        widget=forms.PasswordInput(attrs={"class": BOOTSTRAP_INPUT}),
    )
    error_messages = {
        "invalid_login": "اسم المستخدم أو كلمة المرور غير صحيحة.",
        "inactive": "هذا الحساب غير مُفعّل، يرجى مراجعة المسؤول.",
    }


class UserCreateForm(UserCreationForm):
    class Meta:
        model = User
        fields = ("username", "first_name", "last_name", "email", "phone", "role", "site", "is_active")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name, field in self.fields.items():
            if isinstance(field.widget, (forms.Select,)):
                field.widget.attrs["class"] = BOOTSTRAP_SELECT
            elif isinstance(field.widget, forms.CheckboxInput):
                field.widget.attrs["class"] = "form-check-input"
            else:
                field.widget.attrs["class"] = BOOTSTRAP_INPUT
        self.fields["site"].help_text = "إلزامي لحساب مقدّم الطلب - غير مطلوب لحساب المسؤول"
        self.fields["username"].label = "اسم المستخدم (لتسجيل الدخول)"

    def clean(self):
        cleaned = super().clean()
        role = cleaned.get("role")
        site = cleaned.get("site")
        if role == User.Role.REQUESTER and not site:
            self.add_error("site", "يجب تحديد الموقع لحساب مقدّم الطلب.")
        return cleaned


class UserUpdateForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ("first_name", "last_name", "email", "phone", "role", "site", "is_active")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name, field in self.fields.items():
            if isinstance(field.widget, forms.Select):
                field.widget.attrs["class"] = BOOTSTRAP_SELECT
            elif isinstance(field.widget, forms.CheckboxInput):
                field.widget.attrs["class"] = "form-check-input"
            else:
                field.widget.attrs["class"] = BOOTSTRAP_INPUT

    def clean(self):
        cleaned = super().clean()
        role = cleaned.get("role")
        site = cleaned.get("site")
        if role == User.Role.REQUESTER and not site:
            self.add_error("site", "يجب تحديد الموقع لحساب مقدّم الطلب.")
        return cleaned


class SetPasswordForm(forms.Form):
    new_password1 = forms.CharField(
        label="كلمة المرور الجديدة", widget=forms.PasswordInput(attrs={"class": BOOTSTRAP_INPUT})
    )
    new_password2 = forms.CharField(
        label="تأكيد كلمة المرور", widget=forms.PasswordInput(attrs={"class": BOOTSTRAP_INPUT})
    )

    def clean(self):
        cleaned = super().clean()
        p1, p2 = cleaned.get("new_password1"), cleaned.get("new_password2")
        if p1 and p2 and p1 != p2:
            self.add_error("new_password2", "كلمتا المرور غير متطابقتين.")
        if p1 and len(p1) < 8:
            self.add_error("new_password1", "يجب ألا تقل كلمة المرور عن 8 أحرف.")
        return cleaned
