from django import forms

from .models import Contractor, Technician


def bootstrapify(form):
    for field in form.fields.values():
        if isinstance(field.widget, forms.Select):
            field.widget.attrs["class"] = "form-select"
        elif isinstance(field.widget, forms.CheckboxInput):
            field.widget.attrs["class"] = "form-check-input"
        elif isinstance(field.widget, forms.Textarea):
            field.widget.attrs["class"] = "form-control"
            field.widget.attrs["rows"] = 3
        else:
            field.widget.attrs["class"] = "form-control"
    return form


class TechnicianForm(forms.ModelForm):
    class Meta:
        model = Technician
        fields = ["name", "phone", "email", "base_site", "specialty", "hire_date", "is_active", "notes"]
        widgets = {"hire_date": forms.DateInput(attrs={"type": "date"})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        bootstrapify(self)


class ContractorForm(forms.ModelForm):
    class Meta:
        model = Contractor
        fields = [
            "company_name", "contact_person", "phone", "email",
            "specialty", "region", "pricing_notes", "is_active", "notes",
        ]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        bootstrapify(self)
