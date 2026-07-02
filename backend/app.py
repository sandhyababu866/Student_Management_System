from flask import Flask, render_template, request, redirect, url_for
import sqlite3

app = Flask(__name__,
            template_folder='../frontend/templates',
            static_folder='../frontend/static')


# ---------------- DATABASE ----------------
def get_db_connection():
    conn = sqlite3.connect('database.db')
    conn.row_factory = sqlite3.Row   # ✅ allows student["name"]
    return conn


def create_table():
    conn = get_db_connection()
    conn.execute('''
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            age INTEGER
        )
    ''')
    conn.close()


create_table()


# ---------------- ROUTES ----------------

@app.route('/')
def index():
    conn = get_db_connection()
    students = conn.execute('SELECT * FROM students').fetchall()
    conn.close()
    return render_template('index.html', students=students)


@app.route('/add', methods=['GET', 'POST'])
def add():
    if request.method == 'POST':
        name = request.form['name']
        age = request.form['age']

        conn = get_db_connection()
        conn.execute('INSERT INTO students (name, age) VALUES (?, ?)', (name, age))
        conn.commit()
        conn.close()

        return redirect(url_for('index'))

    return render_template('add.html')


@app.route('/delete/<int:id>')
def delete(id):
    conn = get_db_connection()
    conn.execute('DELETE FROM students WHERE id=?', (id,))
    conn.commit()
    conn.close()

    return redirect(url_for('index'))


@app.route('/edit/<int:id>', methods=['GET', 'POST'])
def edit(id):
    conn = get_db_connection()

    if request.method == 'POST':
        name = request.form['name']
        age = request.form['age']

        conn.execute('UPDATE students SET name=?, age=? WHERE id=?',
                     (name, age, id))
        conn.commit()
        conn.close()

        return redirect(url_for('index'))

    student = conn.execute('SELECT * FROM students WHERE id=?', (id,)).fetchone()
    conn.close()

    return render_template('edit.html', student=student)


# ---------------- RUN ----------------
if __name__ == '__main__':
    app.run(debug=True)