from django import forms

from .models import SparePart, TicketPartUsage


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


class SparePartForm(forms.ModelForm):
    class Meta:
        model = SparePart
        fields = ["name", "code", "unit", "site", "quantity_on_hand", "reorder_level", "unit_cost", "is_active", "notes"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        bootstrapify(self)


class StockReceiveForm(forms.Form):
    quantity = forms.DecimalField(label="الكمية المضافة", min_value=0.01, max_digits=10, decimal_places=2)
    note = forms.CharField(label="ملاحظة", required=False)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        bootstrapify(self)


class TicketPartUsageForm(forms.Form):
    spare_part = forms.ModelChoiceField(label="القطعة", queryset=SparePart.objects.filter(is_active=True))
    quantity = forms.DecimalField(label="الكمية المستخدمة", min_value=0.01, max_digits=10, decimal_places=2)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        bootstrapify(self)
