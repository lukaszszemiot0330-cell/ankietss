# System Ankiet - Aplikacja Webowa do Tworzenia i Analizy Ankiet

Aplikacja webowa do tworzenia ankiet z pytaniami wielokrotnego wyboru, zbierania odpowiedzi i analizy statystycznej z wykresami.

## Funkcjonalności

- ✅ **Tworzenie ankiet** - Formularz do tworzenia ankiet z pytaniami wielokrotnego wyboru
- ✅ **Wypełnianie ankiet** - Interfejs do wypełniania ankiet przez użytkowników
- ✅ **Statystyki** - Podgląd wyników z liczbą głosów i procentami
- ✅ **Wykresy** - Wizualizacja wyników za pomocą wykresów słupkowych (Chart.js)
- ✅ **API** - REST API do zarządzania ankietami i pobierania wyników
- ✅ **Baza danych** - SQLite do przechowywania ankiet i odpowiedzi

## Wymagania

- Python 3.7+
- pip (menedżer pakietów Python)

## Instalacja

1. Zainstaluj zależności:
```bash
pip install -r requirements.txt
```

## Uruchomienie

1. Uruchom aplikację:
```bash
python app.py
```

2. Otwórz przeglądarkę i przejdź do:
```
http://localhost:5000
```

## Struktura projektu

```
Ankiety90/
├── app.py              # Główny plik aplikacji Flask
├── requirements.txt    # Zależności Python
├── ankiety.db         # Baza danych SQLite (tworzona automatycznie)
├── templates/         # Szablony HTML
│   ├── index.html     # Strona główna z listą ankiet
│   ├── tworz.html     # Formularz tworzenia ankiet
│   ├── ankieta.html   # Strona wypełniania ankiety
│   └── statystyki.html # Strona ze statystykami i wykresami
└── README.md          # Ten plik
```

## API Endpoints

### Pobierz wszystkie ankiety
```
GET /api/ankiety
```

### Utwórz nową ankietę
```
POST /api/ankieta
Content-Type: application/json

{
  "tytul": "Tytuł ankiety",
  "opis": "Opis ankiety",
  "pytania": [
    {
      "pytanie": "Treść pytania",
      "opcje": ["Opcja 1", "Opcja 2", "Opcja 3"]
    }
  ]
}
```

### Pobierz szczegóły ankiety
```
GET /api/ankieta/{id}
```

### Zapisz odpowiedź na ankietę
```
POST /api/odpowiedz
Content-Type: application/json

{
  "ankieta_id": 1,
  "odpowiedzi": ["Opcja 1", "Opcja 2"]
}
```

### Pobierz wyniki ankiety
```
GET /api/wyniki/{id}
```

### Usuń ankietę
```
DELETE /api/ankieta/{id}
```

## Przykład użycia API

```python
import requests

# Utwórz ankietę
response = requests.post('http://localhost:5000/api/ankieta', json={
    'tytul': 'Ulubione owoce',
    'opis': 'Wybierz swój ulubiony owoc',
    'pytania': [
        {
            'pytanie': 'Który owoc lubisz najbardziej?',
            'opcje': ['Jabłko', 'Banana', 'Pomarańcza', 'Gruszka']
        }
    ]
})
ankieta_id = response.json()['id']

# Pobierz wyniki
wyniki = requests.get(f'http://localhost:5000/api/wyniki/{ankieta_id}').json()
print(wyniki)
```

## Technologie

- **Backend**: Flask (Python)
- **Baza danych**: SQLite
- **Frontend**: HTML5, CSS3, JavaScript (Vanilla)
- **Wykresy**: Chart.js
- **CORS**: Flask-CORS

## Licencja

Projekt stworzony w celach edukacyjnych.
