from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm


class RejestracjaForm(UserCreationForm):
    class Meta(UserCreationForm.Meta):
        fields = ['username']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for pole in self.fields.values():
            pole.widget.attrs['class'] = 'form-control'


class LogowanieForm(AuthenticationForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for pole in self.fields.values():
            pole.widget.attrs['class'] = 'form-control'
