from flask import Flask, flash, render_template, request, redirect, session, url_for
from werkzeug.security import generate_password_hash, check_password_hash
import mysql.connector
from mysql.connector import errorcode

app = Flask(__name__)
app.secret_key = 'your_secret_key' 

# XAMPP MySQL config - uses existing DB "auctionhub_db"
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': '',
    'database': 'auctionhub_db'
}

def get_db_connection():
    """Return a mysql-connector connection to the DB."""
    return mysql.connector.connect(**DB_CONFIG)

# ---------------- ROUTES ----------------

@app.route('/')
def home():
    return render_template('home.html')

@app.route('/residential')
def residential():
    return render_template('residential.html')

@app.route('/commercial')
def commercial():
    return render_template('commercial.html')

@app.route('/land')
def land():
    return render_template('land.html')

@app.route('/vehicles')
def vehicles():
    return render_template('vehicles.html')

@app.route('/contact')
def contact():
    return render_template('contact.html')

@app.route('/contact_logged_in')
def contact_logged_in():
    return render_template('contact_logged_in.html')

@app.route('/placebid')
def placebid():
    return render_template('placebid.html')

@app.route('/seller_register')
def seller_register():
    return render_template('seller_register.html')

# ---------- Bid Routes ----------
@app.route('/placebid11')
def placebid11():
    return render_template('placebid11.html')

@app.route('/placebid12')
def placebid12():
    return render_template('placebid12.html')

@app.route('/placebid13')
def placebid13():
    return render_template('placebid13.html')

@app.route('/placebid14')
def placebid14():
    return render_template('placebid14.html')

@app.route('/placebid15')
def placebid15():
    return render_template('placebid15.html')

@app.route('/placebid16')
def placebid16():
    return render_template('placebid16.html')

# ---------- Seller Signup ----------
@app.route('/seller_signup', methods=['GET', 'POST'])
def seller_signup():
    message = None

    if request.method == 'POST':
        first_name = request.form.get('first_name', '').strip()
        last_name = request.form.get('last_name', '').strip()
        username = request.form.get('username', '').strip()
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '')

        # Validate required fields
        if not all([first_name, last_name, username, email, password]):
            message = "All fields are required."
            return render_template('seller_register.html', message=message)

        # Hash the password before storing
        hashed_password = generate_password_hash(password)

        conn = None
        cursor = None
        try:
            conn = get_db_connection()
            cursor = conn.cursor()

            # Check if username or email already exists
            cursor.execute("SELECT 1 FROM sellers WHERE username=%s OR email=%s LIMIT 1", (username, email))
            existing_user = cursor.fetchone()

            if existing_user:
                message = "Username or email already exists. Please try another."
                return render_template('seller_register.html', message=message)

            cursor.execute("""
                INSERT INTO sellers (first_name, last_name, username, email, password)
                VALUES (%s, %s, %s, %s, %s)
            """, (first_name, last_name, username, email, hashed_password))
            conn.commit()

            flash("Your seller account has been created successfully! Please log in.", "success")
            return redirect(url_for('seller_login'))

        except mysql.connector.Error as err:
            if conn:
                conn.rollback()
            message = f"Database Error: {err}"
            return render_template('seller_register.html', message=message)
        finally:
            try:
                if cursor:
                    cursor.close()
            finally:
                if conn:
                    conn.close()

    # GET -> show the seller registration form
    return render_template('seller_register.html', message=message)

# ---------- Seller Login ----------
@app.route('/seller_login', methods=['GET', 'POST'])
def seller_login():
    message = None

    if request.method == 'POST':
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '')

        if not email or not password:
            message = "Please enter both email and password."
            return render_template('seller_login.html', message=message)

        conn = None
        cursor = None
        seller = None
        try:
            conn = get_db_connection()
            cursor = conn.cursor(dictionary=True)
            cursor.execute("SELECT seller_id, first_name, password FROM sellers WHERE email = %s LIMIT 1", (email,))
            seller = cursor.fetchone()
        except mysql.connector.Error as err:
            message = f"Database Error: {err}"
            return render_template('seller_login.html', message=message)
        finally:
            try:
                if cursor:
                    cursor.close()
            finally:
                if conn:
                    conn.close()

        if seller and check_password_hash(seller['password'], password):
            session['seller_id'] = seller['seller_id']
            session['seller_name'] = seller['first_name']
            flash('Login successful!', 'success')
            return redirect(url_for('seller_dashboard'))
        else:
            message = "Invalid email or password."

    # GET or failed POST
    return render_template('seller_login.html', message=message)

# ---------- Seller Dashboard (after login) ----------
@app.route('/seller_dashboard')
def seller_dashboard():
    if 'seller_id' not in session:
        return redirect(url_for('seller_login'))
    return render_template('seller_dashboard.html', seller_name=session.get('seller_name', ''))

# ---------- Logout ----------
@app.route('/seller_logout')
def seller_logout():
    session.clear()
    flash('You have been logged out successfully!', 'info')
    return redirect(url_for('seller_login'))

@app.route('/home_logged_in')
def home_logged_in():
    return render_template('home_logged_in.html')

@app.route('/residential_logged_in')
def residential_logged_in():
    return render_template('residential_logged_in.html')

@app.route('/commercial_logged_in')
def commercial_logged_in():
    return render_template('commercial_logged_in.html')

@app.route('/land_logged_in')
def land_logged_in():
    return render_template('land_logged_in.html')

@app.route('/vehicles_logged_in')
def vehicles_logged_in():
    return render_template('vehicles_logged_in.html')

@app.route('/mybids')
def mybids():
    return render_template('mybids.html')

@app.route('/profile')
def profile():
    if 'logged_in' not in session:
        return redirect('/login')

    conn = get_db_connection()
    user = None
    cur = None
    try:
        cur = conn.cursor(dictionary=True)
        cur.execute("SELECT first_name, last_name, email FROM users WHERE id = %s", (session['user_id'],))
        user = cur.fetchone()
    finally:
        try:
            if cur:
                cur.close()
        finally:
            conn.close()

    # Fallback: use session if user not found in DB
    if not user:
        user = {
            'first_name': session.get('username', '').split(' ')[0],
            'last_name': ' ',
            'email': session.get('identity', '')
        }

    full_name = f"{user.get('first_name', '')} {user.get('last_name', '')}".strip()
    return render_template('profile.html', name=full_name, email=user.get('email'))

# ---------------- REGISTER (buyer) ----------------

@app.route('/register', methods=['GET', 'POST'])
def register():
    if 'logged_in' in session:
        return redirect('/')

    if request.method == 'POST':
        f = request.form

        # Validate required fields
        if not all([f.get('first_name'), f.get('last_name'), f.get('username'), f.get('email'), f.get('password')]):
            return render_template('register.html', message="All fields are required.")

        if f['password'] != f.get('confirm_password'):
            return render_template('register.html', message="Passwords do not match.")

        # Hash the password
        pw_hash = generate_password_hash(f['password'])

        # Insert new user
        conn = get_db_connection()
        cur = None
        try:
            cur = conn.cursor()
            sql = """
                INSERT INTO users (first_name, last_name, username, email, password_hash)
                VALUES (%s, %s, %s, %s, %s)
            """
            cur.execute(sql, (
                f['first_name'],
                f['last_name'],
                f['username'],
                f['email'],
                pw_hash
            ))
            conn.commit()
            return render_template('register.html', message="Your account has been created successfully!")
        except mysql.connector.Error as err:
            conn.rollback()
            if err.errno == errorcode.ER_DUP_ENTRY:
                return render_template('register.html', message="Email or username already exists.")
            return render_template('register.html', message="Registration failed. Please try again.")
        finally:
            try:
                if cur:
                    cur.close()
            finally:
                conn.close()

    return render_template('register.html')

# ---------------- LOGIN (buyer) ----------------

@app.route('/login', methods=['GET', 'POST'])
def login():
    if 'logged_in' in session:
        return redirect('/')

    if request.method == 'POST':
        username_or_email = request.form.get('username') or request.form.get('email')
        password = request.form.get('password')

        if not username_or_email or not password:
            return render_template('login.html', message="All fields are required.")

        conn = get_db_connection()
        cur = None
        try:
            cur = conn.cursor(dictionary=True)
            cur.execute("""
                SELECT * FROM users
                WHERE username = %s OR email = %s
                LIMIT 1
            """, (username_or_email, username_or_email))
            user = cur.fetchone()
        finally:
            try:
                if cur:
                    cur.close()
            finally:
                conn.close()

        if not user or not check_password_hash(user['password_hash'], password):
            return render_template('login.html', message="Invalid username/email or password.")

        # Create session
        session['logged_in'] = True
        session['user_id'] = user['id']
        session['username'] = user['username']
        session['email'] = user['email']

        return redirect('/home_logged_in')

    return render_template('login.html')

@app.route('/logout', methods=['GET', 'POST'])
def logout():
    session.clear()
    return redirect('/login')

# ---------------- RUN APP ----------------

if __name__ == '__main__':
    app.run(debug=True)