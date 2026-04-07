from flask import Flask, render_template, request, redirect
import sqlite3

app = Flask(__name__)

def init_db():
    conn = sqlite3.connect('database.db')

    conn.execute('''
        CREATE TABLE IF NOT EXISTS crops (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            soil TEXT,
            season TEXT
        )
    ''')

    conn.execute('''
        CREATE TABLE IF NOT EXISTS schedules (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            crop_id INTEGER,
            activity TEXT,
            time TEXT
        )
    ''')

    conn.commit()
    conn.close()

@app.route('/')
def index():
    conn = sqlite3.connect('database.db')
    crops = conn.execute('SELECT * FROM crops').fetchall()
    schedules = conn.execute('SELECT * FROM schedules').fetchall()
    conn.close()

    return render_template('index.html', crops=crops, schedules=schedules)

@app.route('/add', methods=['POST'])
def add():
    name = request.form['name']
    soil = request.form['soil']
    season = request.form['season']

    activities = request.form.getlist('activity')
    times = request.form.getlist('time')

    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()

    cursor.execute('INSERT INTO crops (name, soil, season) VALUES (?, ?, ?)',
                   (name, soil, season))

    crop_id = cursor.lastrowid

    for act, t in zip(activities, times):
        if act and t:
            cursor.execute('INSERT INTO schedules (crop_id, activity, time) VALUES (?, ?, ?)',
                           (crop_id, act, t))

    conn.commit()
    conn.close()

    return redirect('/')

@app.route('/admin')
def admin():
    conn = sqlite3.connect('database.db')
    data = conn.execute('''
        SELECT crops.name, crops.soil, crops.season,
               schedules.activity, schedules.time
        FROM crops
        JOIN schedules ON crops.id = schedules.crop_id
    ''').fetchall()
    conn.close()

    return render_template('admin.html', data=data)

if __name__ == '__main__':
    init_db()
    app.run(host='0.0.0.0', port=5000)