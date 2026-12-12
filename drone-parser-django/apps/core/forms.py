from django import forms
from .models import ContactEnquiry


class ContactForm(forms.ModelForm):
    class Meta:
        model = ContactEnquiry
        fields = ['name', 'email', 'phone', 'enquiry_type', 'location', 'message']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'w-full px-4 py-3 rounded-lg border border-gray-200 focus:border-gray-400 focus:ring-1 focus:ring-gray-400 outline-none transition-colors', 'placeholder': 'Your name'}),
            'email': forms.EmailInput(attrs={'class': 'w-full px-4 py-3 rounded-lg border border-gray-200 focus:border-gray-400 focus:ring-1 focus:ring-gray-400 outline-none transition-colors', 'placeholder': 'you@example.com'}),
            'phone': forms.TextInput(attrs={'class': 'w-full px-4 py-3 rounded-lg border border-gray-200 focus:border-gray-400 focus:ring-1 focus:ring-gray-400 outline-none transition-colors', 'placeholder': 'Optional'}),
            'enquiry_type': forms.Select(attrs={'class': 'w-full px-4 py-3 rounded-lg border border-gray-200 focus:border-gray-400 focus:ring-1 focus:ring-gray-400 outline-none transition-colors bg-white'}),
            'location': forms.TextInput(attrs={'class': 'w-full px-4 py-3 rounded-lg border border-gray-200 focus:border-gray-400 focus:ring-1 focus:ring-gray-400 outline-none transition-colors', 'placeholder': 'e.g. Dingle, Killarney, Rossbeigh...'}),
            'message': forms.Textarea(attrs={'class': 'w-full px-4 py-3 rounded-lg border border-gray-200 focus:border-gray-400 focus:ring-1 focus:ring-gray-400 outline-none transition-colors', 'rows': 5, 'placeholder': 'Tell me about your project...'}),
        }
