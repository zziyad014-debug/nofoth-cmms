from django import forms

from assets.models import Equipment
from locations.models import Site
from workforce.models import Contractor, Technician

from .models import Ticket


def bootstrapify(form):
    for field in form.fields.values():
        if isinstance(field.widget, forms.Select):
            field.widget.attrs["class"] = "form-select"
        elif isinstance(field.widget, forms.CheckboxInput):
            field.widget.attrs["class"] = "form-check-input"
        elif isinstance(field.widget, forms.Textarea):
            field.widget.attrs.update({"class": "form-control", "rows": 4})
        else:
            field.widget.attrs["class"] = "form-control"
    return form


class TicketCreateForm(forms.ModelForm):
    class Meta:
        model = Ticket
        fields = ["site", "fault_type", "description", "priority", "equipment", "requester_name"]
        widgets = {"description": forms.Textarea(attrs={"rows": 4})}

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        bootstrapify(self)
        self.fields["equipment"].required = False
        self.fields["requester_name"].label = "اسم مقدّم الطلب"
        self.fields["equipment"].help_text = "اختياري - اربط التذكرة بمعدة مسجّلة إن وجدت"

        if user is not None and not user.is_admin_role:
            # مقدّم الطلب مقيّد بموقعه فقط، ولا يمكنه تعديله
            self.fields["site"].queryset = Site.objects.filter(pk=user.site_id)
            self.fields["site"].initial = user.site_id
            self.fields["site"].disabled = True
            self.fields["equipment"].queryset = Equipment.objects.filter(site_id=user.site_id, is_active=True)
            if not self.initial.get("requester_name"):
                self.fields["requester_name"].initial = user.get_full_name() or user.username
        else:
            self.fields["equipment"].queryset = Equipment.objects.filter(is_active=True).select_related("site")


class TicketAssignForm(forms.Form):
    technician = forms.ModelChoiceField(
        label="فني داخلي", queryset=Technician.objects.filter(is_active=True), required=False,
    )
    contractor = forms.ModelChoiceField(
        label="مقاول خارجي", queryset=Contractor.objects.filter(is_active=True), required=False,
    )
    note = forms.CharField(label="ملاحظة (اختياري)", required=False, widget=forms.TextInput())

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        bootstrapify(self)

    def clean(self):
        cleaned = super().clean()
        tech, contractor = cleaned.get("technician"), cleaned.get("contractor")
        if tech and contractor:
            raise forms.ValidationError("اختر إما فنيًا داخليًا أو مقاولًا خارجيًا، وليس كليهما.")
        return cleaned


class TicketCostForm(forms.ModelForm):
    class Meta:
        model = Ticket
        fields = ["repair_cost", "used_parts", "parts_description", "quality_rating", "admin_notes"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        bootstrapify(self)
        self.fields["quality_rating"].required = False


class TicketStatusNoteForm(forms.Form):
    note = forms.CharField(label="ملاحظة (اختياري)", required=False, widget=forms.Textarea(attrs={"rows": 2}))

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        bootstrapify(self)


class TicketFilterForm(forms.Form):
    q = forms.CharField(label="بحث في الوصف", required=False)
    site = forms.ModelChoiceField(label="الفرع/الموقع", queryset=Site.objects.all(), required=False)
    status = forms.ChoiceField(label="الحالة", choices=[("", "الكل")] + list(Ticket.Status.choices), required=False)
    priority = forms.ChoiceField(label="الأولوية", choices=[("", "الكل")] + list(Ticket.Priority.choices), required=False)
    technician = forms.ModelChoiceField(label="الفني", queryset=Technician.objects.all(), required=False)
    equipment = forms.ModelChoiceField(label="المعدة", queryset=Equipment.objects.all(), required=False)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        bootstrapify(self)
