from django import forms
from .models import Event, ContactMessage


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

class ContactMessageForm(forms.ModelForm):
    # Honeypot field — real users never see or fill this in.
    # Bots that auto-fill every input on a page will fill it, giving us away.
    website = forms.CharField(required=False, widget=forms.HiddenInput())

    # Hidden timestamp — set when the form is first rendered, checked on submit.
    form_rendered_at = forms.FloatField(required=False, widget=forms.HiddenInput())

    class Meta:
        model = ContactMessage
        fields = ['name', 'email', 'message', 'related_event_url']
        widgets = {
            'message': forms.Textarea(attrs={'rows': 5, 'placeholder': 'What would you like us to know?'}),
            'name': forms.TextInput(attrs={'placeholder': 'Optional'}),
            'email': forms.EmailInput(attrs={'placeholder': 'Optional — only if you\'d like a reply'}),
            'related_event_url': forms.URLInput(attrs={'placeholder': 'Optional: link to a specific event'}),
        }

    def clean_website(self):
        # If this hidden field has anything in it, a bot filled it in — reject.
        value = self.cleaned_data.get('website')
        if value:
            raise forms.ValidationError('Spam detected.')
        return value

    def clean_form_rendered_at(self):
        import time
        rendered_at = self.cleaned_data.get('form_rendered_at')
        if rendered_at:
            elapsed = time.time() - rendered_at
            # Real humans take at least a couple seconds to read and type.
            if elapsed < 2:
                raise forms.ValidationError('Submitted too quickly.')
        return rendered_at