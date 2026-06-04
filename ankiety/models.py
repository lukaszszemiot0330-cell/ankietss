from django.conf import settings
from django.db import models


class Ankieta(models.Model):
    tytul = models.CharField(max_length=200)
    opis = models.TextField(blank=True)
    autor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='ankiety',
    )
    data_utworzenia = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-data_utworzenia']

    def __str__(self):
        return self.tytul


class Pytanie(models.Model):
    JEDEN = 'jeden'
    WIELE = 'wiele'
    TYP_CHOICES = [
        (JEDEN, 'Jednokrotny wybór'),
        (WIELE, 'Wielokrotny wybór'),
    ]

    ankieta = models.ForeignKey(
        Ankieta,
        on_delete=models.CASCADE,
        related_name='pytania',
    )
    tresc = models.CharField(max_length=300)
    typ = models.CharField(max_length=10, choices=TYP_CHOICES, default=JEDEN)
    kolejnosc = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['kolejnosc', 'id']

    def __str__(self):
        return self.tresc


class Opcja(models.Model):
    pytanie = models.ForeignKey(
        Pytanie,
        on_delete=models.CASCADE,
        related_name='opcje',
    )
    tresc = models.CharField(max_length=200)

    def __str__(self):
        return self.tresc


class Odpowiedz(models.Model):
    """Jedno wypełnienie ankiety przez jedną osobę."""
    ankieta = models.ForeignKey(
        Ankieta,
        on_delete=models.CASCADE,
        related_name='odpowiedzi',
    )
    data_wypelnienia = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'Odpowiedź #{self.id} ({self.ankieta.tytul})'


class Wybor(models.Model):
    """Pojedyncza zaznaczona opcja w ramach jednego wypełnienia."""
    odpowiedz = models.ForeignKey(
        Odpowiedz,
        on_delete=models.CASCADE,
        related_name='wybory',
    )
    opcja = models.ForeignKey(
        Opcja,
        on_delete=models.CASCADE,
        related_name='wybory',
    )

    def __str__(self):
        return self.opcja.tresc
