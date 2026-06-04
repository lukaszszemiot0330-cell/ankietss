from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.views import View
from django.views.generic import ListView, DetailView, DeleteView

from .models import Ankieta, Pytanie, Opcja, Odpowiedz, Wybor


class ListaAnkietView(ListView):
    model = Ankieta
    template_name = 'ankiety/lista.html'
    context_object_name = 'ankiety'
    paginate_by = 10

    def get_queryset(self):
        qs = Ankieta.objects.select_related('autor')
        q = self.request.GET.get('q')
        if q:
            qs = qs.filter(Q(tytul__icontains=q) | Q(opis__icontains=q))
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['q'] = self.request.GET.get('q', '')
        return ctx


class TworzAnkieteView(LoginRequiredMixin, View):
    template_name = 'ankiety/tworz.html'

    def get(self, request):
        return render(request, self.template_name)

    def post(self, request):
        tytul = request.POST.get('tytul', '').strip()
        opis = request.POST.get('opis', '').strip()
        tresci = request.POST.getlist('pytanie_tresc')
        typy = request.POST.getlist('pytanie_typ')
        opcje_blok = request.POST.getlist('pytanie_opcje')

        if not tytul:
            messages.error(request, 'Podaj tytuł ankiety.')
            return render(request, self.template_name)

        ankieta = Ankieta.objects.create(tytul=tytul, opis=opis, autor=request.user)
        kolejnosc = 0
        for tresc, typ, blok in zip(tresci, typy, opcje_blok):
            tresc = tresc.strip()
            opcje = [w.strip() for w in blok.splitlines() if w.strip()]
            if not tresc or len(opcje) < 2:
                continue
            pytanie = Pytanie.objects.create(
                ankieta=ankieta,
                tresc=tresc,
                typ=typ if typ in (Pytanie.JEDEN, Pytanie.WIELE) else Pytanie.JEDEN,
                kolejnosc=kolejnosc,
            )
            kolejnosc += 1
            for tresc_opcji in opcje:
                Opcja.objects.create(pytanie=pytanie, tresc=tresc_opcji)

        if not ankieta.pytania.exists():
            ankieta.delete()
            messages.error(request, 'Dodaj co najmniej jedno pytanie z minimum 2 opcjami.')
            return render(request, self.template_name)

        messages.success(request, 'Ankieta została utworzona.')
        return redirect('wypelnij_ankiete', pk=ankieta.pk)


class WypelnijAnkieteView(DetailView):
    model = Ankieta
    template_name = 'ankiety/wypelnij.html'
    context_object_name = 'ankieta'

    def get_queryset(self):
        return Ankieta.objects.prefetch_related('pytania__opcje')


class ZapiszOdpowiedzView(View):
    def post(self, request, pk):
        ankieta = get_object_or_404(
            Ankieta.objects.prefetch_related('pytania__opcje'), pk=pk
        )
        # Najpierw walidacja - każde pytanie musi mieć odpowiedź.
        zebrane = []
        for pytanie in ankieta.pytania.all():
            zaznaczone = request.POST.getlist(f'pytanie_{pytanie.id}')
            if not zaznaczone:
                messages.error(request, f'Odpowiedz na wszystkie pytania (brak: "{pytanie.tresc}").')
                return redirect('wypelnij_ankiete', pk=pk)
            if pytanie.typ == Pytanie.JEDEN:
                zaznaczone = zaznaczone[:1]
            zebrane.append((pytanie, zaznaczone))

        odpowiedz = Odpowiedz.objects.create(ankieta=ankieta)
        for pytanie, zaznaczone in zebrane:
            for opcja_id in zaznaczone:
                opcja = pytanie.opcje.filter(id=opcja_id).first()
                if opcja:
                    Wybor.objects.create(odpowiedz=odpowiedz, opcja=opcja)

        messages.success(request, 'Dziękujemy! Twoja odpowiedź została zapisana.')
        return redirect('statystyki', pk=pk)


class StatystykiView(DetailView):
    model = Ankieta
    template_name = 'ankiety/statystyki.html'
    context_object_name = 'ankieta'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ankieta = self.object
        liczba_odpowiedzi = ankieta.odpowiedzi.count()

        wyniki = []
        for pytanie in ankieta.pytania.all():
            opcje = pytanie.opcje.annotate(liczba=Count('wybory'))
            wyniki.append({
                'pytanie': pytanie.tresc,
                'typ': pytanie.typ,
                'etykiety': [o.tresc for o in opcje],
                'wartosci': [o.liczba for o in opcje],
            })

        ctx['liczba_odpowiedzi'] = liczba_odpowiedzi
        ctx['wyniki'] = wyniki
        return ctx


class UsunAnkieteView(LoginRequiredMixin, UserPassesTestMixin, DeleteView):
    model = Ankieta
    template_name = 'ankiety/usun.html'
    success_url = reverse_lazy('lista_ankiet')

    def test_func(self):
        # Usuwać może tylko autor ankiety.
        return self.get_object().autor == self.request.user
