from flask import Flask, render_template, request, jsonify, session, redirect, url_for
from flask_cors import CORS
import sqlite3
import json
from datetime import datetime
import os
import hashlib
from functools import wraps

app = Flask(__name__)
app.secret_key = 'twoj_tajny_klucz_do_sesji_zmien_to_w_produkcji'
CORS(app)

DB_NAME = 'ankiety.db'

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            login TEXT UNIQUE NOT NULL,
            haslo TEXT NOT NULL,
            data_utworzenia TEXT NOT NULL
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS ankiety (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            tytul TEXT NOT NULL,
            opis TEXT,
            data_utworzenia TEXT NOT NULL,
            pytania TEXT NOT NULL,
            user_id INTEGER,
            FOREIGN KEY (user_id) REFERENCES users (id)
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS odpowiedzi (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ankieta_id INTEGER NOT NULL,
            odpowiedzi TEXT NOT NULL,
            data_wypelnienia TEXT NOT NULL,
            FOREIGN KEY (ankieta_id) REFERENCES ankiety (id)
        )
    ''')

    cursor.execute("PRAGMA table_info(ankiety)")
    columns = [column[1] for column in cursor.fetchall()]
    if 'user_id' not in columns:
        cursor.execute('ALTER TABLE ankiety ADD COLUMN user_id INTEGER')
    
    conn.commit()
    conn.close()

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return jsonify({'error': 'Musisz być zalogowany'}), 401
        return f(*args, **kwargs)
    return decorated_function

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/login')
def login_page():
    return render_template('login.html')

@app.route('/register')
def register_page():
    return render_template('register.html')

@app.route('/zmien-haslo')
def zmien_haslo():
    if 'user_id' not in session:
        return redirect(url_for('login_page'))
    return render_template('zmien_haslo.html')

@app.route('/tworz')
def tworz():
    if 'user_id' not in session:
        return redirect(url_for('login_page'))
    return render_template('tworz.html')

@app.route('/ankieta/<int:ankieta_id>')
def ankieta(ankieta_id):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute('SELECT id, tytul, opis, pytania FROM ankiety WHERE id = ?', (ankieta_id,))
    ankieta = cursor.fetchone()
    conn.close()
    
    if ankieta:
        return render_template('ankieta.html', ankieta=ankieta)
    return "Ankieta nie znaleziona", 404

@app.route('/statystyki/<int:ankieta_id>')
def statystyki(ankieta_id):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute('SELECT id, tytul, opis, pytania FROM ankiety WHERE id = ?', (ankieta_id,))
    ankieta = cursor.fetchone()
    conn.close()
    
    if ankieta:
        return render_template('statystyki.html', ankieta=ankieta)
    return "Ankieta nie znaleziona", 404

# API Endpoints
@app.route('/api/ankiety', methods=['GET'])
def pobierz_ankiety():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute('SELECT id, tytul, opis, data_utworzenia FROM ankiety ORDER BY data_utworzenia DESC')
    ankiety = cursor.fetchall()
    conn.close()
    
    result = []
    for a in ankiety:
        result.append({
            'id': a[0],
            'tytul': a[1],
            'opis': a[2],
            'data_utworzenia': a[3]
        })
    
    return jsonify(result)

@app.route('/api/ankieta', methods=['POST'])
@login_required
def utworz_ankiete():
    data = request.json
    tytul = data.get('tytul')
    opis = data.get('opis', '')
    pytania = json.dumps(data.get('pytania', []))
    data_utworzenia = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    user_id = session.get('user_id')
    
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute('INSERT INTO ankiety (tytul, opis, data_utworzenia, pytania, user_id) VALUES (?, ?, ?, ?, ?)',
                   (tytul, opis, data_utworzenia, pytania, user_id))
    ankieta_id = cursor.lastrowid
    conn.commit()
    conn.close()
    
    return jsonify({'id': ankieta_id, 'status': 'success'})

@app.route('/api/ankieta/<int:ankieta_id>', methods=['GET'])
def pobierz_ankiete(ankieta_id):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute('SELECT id, tytul, opis, pytania FROM ankiety WHERE id = ?', (ankieta_id,))
    ankieta = cursor.fetchone()
    conn.close()
    
    if ankieta:
        return jsonify({
            'id': ankieta[0],
            'tytul': ankieta[1],
            'opis': ankieta[2],
            'pytania': json.loads(ankieta[3])
        })
    return jsonify({'error': 'Ankieta nie znaleziona'}), 404

@app.route('/api/odpowiedz', methods=['POST'])
def zapisz_odpowiedz():
    data = request.json
    ankieta_id = data.get('ankieta_id')
    odpowiedzi = json.dumps(data.get('odpowiedzi', []))
    data_wypelnienia = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute('INSERT INTO odpowiedzi (ankieta_id, odpowiedzi, data_wypelnienia) VALUES (?, ?, ?)',
                   (ankieta_id, odpowiedzi, data_wypelnienia))
    conn.commit()
    conn.close()
    
    return jsonify({'status': 'success'})

@app.route('/api/wyniki/<int:ankieta_id>', methods=['GET'])
def pobierz_wyniki(ankieta_id):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    cursor.execute('SELECT pytania FROM ankiety WHERE id = ?', (ankieta_id,))
    ankieta = cursor.fetchone()
    
    if not ankieta:
        conn.close()
        return jsonify({'error': 'Ankieta nie znaleziona'}), 404
    
    pytania = json.loads(ankieta[0])
    
    cursor.execute('SELECT odpowiedzi FROM odpowiedzi WHERE ankieta_id = ?', (ankieta_id,))
    wszystkie_odpowiedzi = cursor.fetchall()
    conn.close()
    
    wyniki = []
    for i, pytanie in enumerate(pytania):
        licznik = {opcja: 0 for opcja in pytanie['opcje']}
        for odp in wszystkie_odpowiedzi:
            odp_json = json.loads(odp[0])
            if i >= len(odp_json):
                continue
            wybrane = odp_json[i]
            # pytanie wielokrotnego wyboru zapisuje listę zaznaczonych opcji
            if not isinstance(wybrane, list):
                wybrane = [wybrane]
            for opcja in wybrane:
                if opcja in licznik:
                    licznik[opcja] += 1
        
        wyniki.append({
            'pytanie': pytanie['pytanie'],
            'typ': pytanie.get('typ', 'jeden'),
            'opcje': pytanie['opcje'],
            'licznik': licznik,
            'laczna_liczba_odpowiedzi': len(wszystkie_odpowiedzi)
        })
    
    return jsonify({
        'ankieta_id': ankieta_id,
        'liczba_odpowiedzi': len(wszystkie_odpowiedzi),
        'wyniki': wyniki
    })

@app.route('/api/ankieta/<int:ankieta_id>', methods=['DELETE'])
@login_required
def usun_ankiete(ankieta_id):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute('DELETE FROM odpowiedzi WHERE ankieta_id = ?', (ankieta_id,))
    cursor.execute('DELETE FROM ankiety WHERE id = ?', (ankieta_id,))
    conn.commit()
    conn.close()
    
    return jsonify({'status': 'success'})

# Auth API Endpoints
@app.route('/api/register', methods=['POST'])
def register_api():
    data = request.json
    login = data.get('login')
    haslo = data.get('haslo')
    
    if not login or not haslo:
        return jsonify({'error': 'Login i hasło są wymagane'}), 400
    
    if len(haslo) < 6:
        return jsonify({'error': 'Hasło musi mieć co najmniej 6 znaków'}), 400
    
    hashed_password = hash_password(haslo)
    data_utworzenia = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    
    try:
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        cursor.execute('INSERT INTO users (login, haslo, data_utworzenia) VALUES (?, ?, ?)',
                       (login, hashed_password, data_utworzenia))
        conn.commit()
        conn.close()
        
        return jsonify({'status': 'success', 'message': 'Konto zostało utworzone'})
    except sqlite3.IntegrityError:
        return jsonify({'error': 'Login jest już zajęty'}), 400

@app.route('/api/login', methods=['POST'])
def login_api():
    data = request.json
    login = data.get('login')
    haslo = data.get('haslo')
    
    if not login or not haslo:
        return jsonify({'error': 'Login i hasło są wymagane'}), 400
    
    hashed_password = hash_password(haslo)
    
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute('SELECT id, login FROM users WHERE login = ? AND haslo = ?', (login, hashed_password))
    user = cursor.fetchone()
    conn.close()
    
    if user:
        session['user_id'] = user[0]
        session['login'] = user[1]
        return jsonify({'status': 'success', 'message': 'Zalogowano pomyślnie'})
    else:
        return jsonify({'error': 'Nieprawidłowy login lub hasło'}), 401

@app.route('/api/logout', methods=['POST'])
def logout():
    session.clear()
    return jsonify({'status': 'success', 'message': 'Wylogowano pomyślnie'})

@app.route('/api/check-auth', methods=['GET'])
def check_auth():
    if 'user_id' in session:
        return jsonify({'authenticated': True, 'login': session.get('login')})
    return jsonify({'authenticated': False})

@app.route('/api/zmien-haslo', methods=['POST'])
@login_required
def zmien_haslo_api():
    data = request.json
    stare_haslo = data.get('stare_haslo')
    nowe_haslo = data.get('nowe_haslo')
    
    if not stare_haslo or not nowe_haslo:
        return jsonify({'error': 'Stare i nowe hasło są wymagane'}), 400
    
    if len(nowe_haslo) < 6:
        return jsonify({'error': 'Nowe hasło musi mieć co najmniej 6 znaków'}), 400
    
    user_id = session.get('user_id')
    
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute('SELECT haslo FROM users WHERE id = ?', (user_id,))
    user = cursor.fetchone()
    
    if not user:
        conn.close()
        return jsonify({'error': 'Użytkownik nie znaleziony'}), 404
    
    if user[0] != hash_password(stare_haslo):
        conn.close()
        return jsonify({'error': 'Nieprawidłowe stare hasło'}), 401
    
    hashed_new_password = hash_password(nowe_haslo)
    cursor.execute('UPDATE users SET haslo = ? WHERE id = ?', (hashed_new_password, user_id))
    conn.commit()
    conn.close()
    
    return jsonify({'status': 'success', 'message': 'Hasło zostało zmienione'})

if __name__ == '__main__':
    init_db()
    app.run(debug=True, port=5000)
