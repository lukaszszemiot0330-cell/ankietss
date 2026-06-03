from django.contrib.auth import login
from django.urls import reverse_lazy
from django.views.generic import CreateView

from .forms import RejestracjaForm


class RejestracjaView(CreateView):
    form_class = RejestracjaForm
    template_name = 'registration/rejestracja.html'
    success_url = reverse_lazy('lista_ankiet')

    def form_valid(self, form):
        # Po poprawnej rejestracji od razu logujemy użytkownika.
        response = super().form_valid(form)
        login(self.request, self.object)
        return response
