from flask import Flask, render_template, request, redirect
import mysql.connector

app = Flask(__name__)

db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="root",
    database="slot_booking"
)

# View all slots
@app.route('/')
def home():
    cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT * FROM slots")
    slots = cursor.fetchall()
    return render_template('index.html', slots=slots)

# Book slot (PREVENT DOUBLE BOOKING)
@app.route('/book/<int:id>', methods=['POST'])
def book(id):
    name = request.form['name']
    cursor = db.cursor()

    # Check if already booked
    cursor.execute("SELECT is_booked FROM slots WHERE id=%s", (id,))
    result = cursor.fetchone()

    if result[0]:   # already booked
        return "Slot already booked ❌"

    # Book slot
    cursor.execute("UPDATE slots SET is_booked=TRUE WHERE id=%s", (id,))
    cursor.execute(
        "INSERT INTO bookings (slot_id, user_name) VALUES (%s, %s)",
        (id, name)
    )
    db.commit()

    return redirect('/')

# View booked slots
@app.route('/booked')
def booked():
    cursor = db.cursor(dictionary=True)
    cursor.execute("""
        SELECT slots.slot_time, bookings.user_name
        FROM bookings
        JOIN slots ON bookings.slot_id = slots.id
    """)
    data = cursor.fetchall()
    return render_template('booked.html', data=data)

if __name__ == '__main__':
    app.run(debug=True)