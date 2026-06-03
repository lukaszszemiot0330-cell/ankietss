# System Ankiet (Django + DRF)

Aplikacja webowa do tworzenia ankiet z pytaniami jednokrotnego i wielokrotnego wyboru,
zbierania odpowiedzi oraz analizy wyników (statystyki + wykresy). Dodatkowo udostępnia
REST API zbudowane w Django REST Framework.

## Funkcjonalności

- **Tworzenie ankiet** - formularz z dynamicznym dodawaniem pytań.
- **Pytania wielokrotnego wyboru** - każde pytanie ma typ: jednokrotny (radio) lub wielokrotny (checkbox).
- **Wypełnianie ankiet** - publiczny formularz, walidacja odpowiedzi.
- **Statystyki** - liczba zaznaczeń każdej opcji.
- **Wykresy wyników** - wykresy słupkowe (Chart.js).
- **API wyników** - REST API (DRF) z pełnym CRUD ankiet oraz endpointem wyników.
- **Konta** - rejestracja, logowanie, wylogowanie, zmiana hasła (wbudowany system auth Django).

## Wymagania

- Python 3.10+
- pip

## Instalacja i uruchomienie

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

Aplikacja: http://127.0.0.1:8000/

Opcjonalnie konto administratora (panel `/admin/`):

```bash
python manage.py createsuperuser
```

## Struktura projektu

```
core/        # ustawienia projektu (settings, urls)
users/       # rejestracja, logowanie, zmiana hasła (formularze + widoki)
ankiety/     # modele, widoki klasowe i logika ankiet
api/         # REST API (serializatory, ViewSet, uprawnienia, router)
templates/   # szablony HTML (Bootstrap 5)
```

## Model danych

- `Ankieta` -> `Pytanie` (typ: `jeden`/`wiele`) -> `Opcja`
- `Odpowiedz` (jedno wypełnienie) -> `Wybor` (zaznaczona opcja)

## REST API

Bazowy adres: `/api/`

- `GET /api/ankiety/` - lista ankiet
- `POST /api/ankiety/` - utworzenie ankiety (zalogowany; pytania i opcje zagnieżdżone)
- `GET /api/ankiety/{id}/` - szczegóły ankiety
- `DELETE /api/ankiety/{id}/` - usunięcie (tylko autor)
- `GET /api/ankiety/{id}/wyniki/` - wyniki ankiety (liczba zaznaczeń każdej opcji)

Przykład odpowiedzi `wyniki`:

```json
{
  "ankieta_id": 1,
  "tytul": "Technologie",
  "liczba_odpowiedzi": 2,
  "wyniki": [
    {"pytanie": "Co znasz?", "typ": "wiele",
     "licznik": {"Python": 2, "JavaScript": 1, "Rust": 1, "Go": 1}}
  ]
}
```

## Technologie

- Backend: Django 5, Django REST Framework
- Baza danych: SQLite
- Frontend: szablony Django + Bootstrap 5
- Wykresy: Chart.js
