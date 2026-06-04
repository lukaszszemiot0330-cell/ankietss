from django.contrib import admin

from .models import Ankieta, Pytanie, Opcja, Odpowiedz, Wybor


class OpcjaInline(admin.TabularInline):
    model = Opcja
    extra = 1


class PytanieInline(admin.TabularInline):
    model = Pytanie
    extra = 1


@admin.register(Ankieta)
class AnkietaAdmin(admin.ModelAdmin):
    list_display = ('tytul', 'autor', 'data_utworzenia')
    inlines = [PytanieInline]


@admin.register(Pytanie)
class PytanieAdmin(admin.ModelAdmin):
    list_display = ('tresc', 'ankieta', 'typ')
    inlines = [OpcjaInline]


admin.site.register(Odpowiedz)
admin.site.register(Wybor)
