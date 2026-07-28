from django import forms

from .models import CustodyExpense, CustodyPeriod, MaintenanceInvoice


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


class CustodyPeriodForm(forms.ModelForm):
    class Meta:
        model = CustodyPeriod
        fields = ["name", "amount", "start_date", "end_date", "status", "notes"]
        widgets = {
            "start_date": forms.DateInput(attrs={"type": "date"}),
            "end_date": forms.DateInput(attrs={"type": "date"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        bootstrapify(self)


class CustodyExpenseForm(forms.ModelForm):
    class Meta:
        model = CustodyExpense
        fields = ["custody_period", "ticket", "site", "expense_type", "amount", "description"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        bootstrapify(self)
        self.fields["custody_period"].queryset = CustodyPeriod.objects.filter(status=CustodyPeriod.Status.OPEN)
        self.fields["ticket"].required = False


class MaintenanceInvoiceForm(forms.ModelForm):
    class Meta:
        model = MaintenanceInvoice
        fields = ["ticket", "billed_site", "amount", "description"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        bootstrapify(self)
        self.fields["ticket"].required = False
