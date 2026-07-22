from django import forms
from .models import Batch, Student


class BatchForm(forms.ModelForm):
    class Meta:
        model = Batch
        fields = ['name', 'description']
        widgets = {
            'name': forms.TextInput(attrs={'placeholder': 'e.g. Data Science - Batch 2026 A'}),
            'description': forms.TextInput(attrs={'placeholder': 'Optional description'}),
        }


class StudentForm(forms.ModelForm):
    class Meta:
        model = Student
        fields = ['batch', 'roll_number', 'name', 'email', 'phone']
        widgets = {
            'roll_number': forms.TextInput(attrs={'placeholder': 'e.g. DS2026001'}),
            'name': forms.TextInput(attrs={'placeholder': 'Full name'}),
            'email': forms.EmailInput(attrs={'placeholder': 'student@example.com'}),
            'phone': forms.TextInput(attrs={'placeholder': 'Phone number'}),
        }
