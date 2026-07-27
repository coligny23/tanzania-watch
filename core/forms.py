from django import forms
from .models import Event


class EventReviewForm(forms.ModelForm):
    class Meta:
        model = Event
        fields = [
            'title', 'title_sw', 'description', 'description_sw',
            'category', 'region', 'latitude', 'longitude',
            'source_url', 'secondary_source_url', 'date_occurred', 'verified',
        ]
        widgets = {
            'description': forms.Textarea(attrs={'rows': 4}),
            'description_sw': forms.Textarea(attrs={'rows': 4}),
            'date_occurred': forms.DateInput(attrs={'type': 'date'}),
        }

class VictimPromotionForm(forms.ModelForm):
    class Meta:
        model = Event
        fields = [
            'title', 'description', 'category', 'casualty_status',
            'region', 'latitude', 'longitude',
            'source_url', 'secondary_source_url', 'date_occurred', 'verified',
        ]
        widgets = {
            'title': forms.TextInput(attrs={'readonly': 'readonly'}),
            'description': forms.Textarea(attrs={'rows': 3, 'readonly': 'readonly'}),
            'category': forms.HiddenInput(),
            'casualty_status': forms.HiddenInput(),
            'date_occurred': forms.DateInput(attrs={'type': 'date'}),
        }