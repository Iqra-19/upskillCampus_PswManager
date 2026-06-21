from flask import Flask, render_template, request, redirect, url_for, session, jsonify, flash
import base64
import os

from database import init_db, add_credential, get_all_credentials, delete_credential, user_exists
from auth import register, login
from encryption import encrypt_data, decrypt_data
from generator import generate_password

app = Flask(__name__)
app.secret_key = os.urandom(24) # Used for secure session signing

# Ensure DB is ready
init_db()

@app.route('/')
def index():
    if 'key' in session:
        return redirect(url_for('dashboard'))
    return redirect(url_for('auth'))

@app.route('/auth', methods=['GET'])
def auth():
    if 'key' in session:
        return redirect(url_for('dashboard'))
    return render_template('auth.html', user_exists=user_exists())

@app.route('/login', methods=['POST'])
def do_login():
    pwd = request.form.get('password')
    key = login(pwd)
    if key is None:
        flash("Incorrect master password.", "error")
        return redirect(url_for('auth'))
    
    # Store derived key securely in the signed session
    session['key'] = base64.b64encode(key).decode('utf-8')
    return redirect(url_for('dashboard'))

@app.route('/register', methods=['POST'])
def do_register():
    pwd = request.form.get('password')
    confirm = request.form.get('confirm_password')
    
    if len(pwd) < 8:
        flash("Master password must be at least 8 characters.", "error")
        return redirect(url_for('auth'))
    if pwd != confirm:
        flash("Passwords do not match.", "error")
        return redirect(url_for('auth'))
        
    if register(pwd):
        flash("Master account created. Please log in.", "success")
    else:
        flash("A master account already exists.", "error")
        
    return redirect(url_for('auth'))

@app.route('/logout')
def logout():
    session.pop('key', None)
    return redirect(url_for('auth'))

@app.route('/dashboard', methods=['GET'])
def dashboard():
    if 'key' not in session:
        return redirect(url_for('auth'))
        
    key = base64.b64decode(session['key'])
    
    decrypted_rows = []
    for cid, enc_site, enc_user, enc_pwd in get_all_credentials():
        try:
            site = decrypt_data(enc_site, key)
            user = decrypt_data(enc_user, key)
            pwd = decrypt_data(enc_pwd, key)
            decrypted_rows.append({'id': cid, 'site': site, 'user': user, 'pwd': pwd})
        except Exception:
            pass # Skip corrupted data
            
    decrypted_rows.sort(key=lambda x: x['site'].lower())
    return render_template('dashboard.html', credentials=decrypted_rows)

@app.route('/add', methods=['POST'])
def add():
    if 'key' not in session:
        return redirect(url_for('auth'))
        
    key = base64.b64decode(session['key'])
    site = request.form.get('website')
    user = request.form.get('username')
    pwd = request.form.get('password')
    
    if site and user and pwd:
        enc_site = encrypt_data(site, key)
        enc_user = encrypt_data(user, key)
        enc_pwd = encrypt_data(pwd, key)
        add_credential(enc_site, enc_user, enc_pwd)
        flash("Credential saved securely.", "success")
    else:
        flash("All fields are required.", "error")
        
    return redirect(url_for('dashboard'))

@app.route('/delete/<int:cid>', methods=['POST'])
def delete(cid):
    if 'key' not in session:
        return redirect(url_for('auth'))
    delete_credential(cid)
    flash("Credential deleted.", "success")
    return redirect(url_for('dashboard'))

@app.route('/generate', methods=['POST'])
def generate():
    data = request.get_json()
    length = int(data.get('length', 16))
    pwd = generate_password(
        length=length,
        use_uppers=data.get('uppercase', True),
        use_lowers=data.get('lowercase', True),
        use_digits=data.get('numbers', True),
        use_symbols=data.get('symbols', True)
    )
    return jsonify({'password': pwd})

if __name__ == '__main__':
    app.run(debug=True, port=5000)
