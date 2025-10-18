from django import forms
from .models import LessonRequest
from profiles.models import TutorProfile

class LessonRequestForm(forms.ModelForm):
    class Meta:
        model = LessonRequest
        fields = ["subject", "tutor"]
        widgets = {
            "subject": forms.Select(attrs={"class": "form-select"}),
            "tutor": forms.Select(attrs={"class": "form-select"}),
        }

    def __init__(self, *args, **kwargs):
        subject_id = kwargs.pop("subject_id", None)
        super().__init__(*args, **kwargs)

        # Eğer bir subject seçilmişse, sadece o subject’e ait eğitmenleri göster
        if subject_id:
            self.fields["tutor"].queryset = TutorProfile.objects.filter(subjects__id=subject_id).select_related("user")
        else:
            self.fields["tutor"].queryset = TutorProfile.objects.none()
