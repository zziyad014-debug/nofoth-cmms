from django import forms

from .models import PMSchedule


def bootstrapify(form):
    for field in form.fields.values():
        if isinstance(field.widget, forms.Select):
            field.widget.attrs["class"] = "form-select"
        elif isinstance(field.widget, forms.CheckboxInput):
            field.widget.attrs["class"] = "form-check-input"
        elif isinstance(field.widget, forms.Textarea):
            field.widget.attrs.update({"class": "form-control", "rows": 3})
        else:
            field.widget.attrs["class"] = "form-control"
    return form


class PMScheduleForm(forms.ModelForm):
    class Meta:
        model = PMSchedule
        fields = [
            "title", "site", "equipment", "category", "frequency_days",
            "assigned_technician", "assigned_contractor", "description",
            "last_done_date", "next_due_date", "is_active",
        ]
        widgets = {
            "last_done_date": forms.DateInput(attrs={"type": "date"}),
            "next_due_date": forms.DateInput(attrs={"type": "date"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        bootstrapify(self)
        self.fields["next_due_date"].required = False
        self.fields["next_due_date"].help_text = "سيُحسب تلقائيًا من تاريخ آخر تنفيذ + التكرار إن تُرك فارغًا"


class PMDoneForm(forms.Form):
    performed_at = forms.DateField(label="تاريخ التنفيذ", widget=forms.DateInput(attrs={"type": "date"}))
    performed_by_text = forms.CharField(label="منفّذ المهمة", required=False)
    notes = forms.CharField(label="ملاحظات", required=False, widget=forms.Textarea(attrs={"rows": 2}))

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        bootstrapify(self)
