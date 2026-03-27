from flask import Flask, render_template, request, redirect, session
from models import db, Exhibitor, Session, User
from config import Config
import os
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.config.from_object(Config)

# 🔐 Secret key for login
app.secret_key = "secret123"

db.init_app(app)

# Create DB
with app.app_context():
    db.create_all()

    # Create default admin
    if not User.query.first():
        admin = User(username="admin", password="admin")
        db.session.add(admin)
        db.session.commit()


# 🔐 LOGIN
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        user = User.query.filter_by(
            username=request.form['username'],
            password=request.form['password']
        ).first()

        if user:
            session['user'] = user.username
            return redirect('/admin')

    return render_template('login.html')


# 🔐 LOGOUT
@app.route('/logout')
def logout():
    session.pop('user', None)
    return redirect('/')


# Home
@app.route('/')
def index():
    exhibitors = Exhibitor.query.filter_by(status='approved').all()
    return render_template('index.html', exhibitors=exhibitors)


# Register
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        file = request.files['image']

        filename = ""
        if file and file.filename != "":
            filename = secure_filename(file.filename)

            upload_path = app.config['UPLOAD_FOLDER']

            try:
                os.makedirs(upload_path)
            except FileExistsError:
                pass

            file.save(os.path.join(upload_path, filename))

        exhibitor = Exhibitor(
            name=request.form['name'],
            description=request.form['description'],
            website=request.form['website'],
            video=request.form['video'],
            image=filename
        )

        db.session.add(exhibitor)
        db.session.commit()

        return redirect('/')

    return render_template('register.html')


# 🔐 Admin (protected)
@app.route('/admin')
def admin():
    if 'user' not in session:
        return redirect('/login')

    exhibitors = Exhibitor.query.all()
    return render_template('admin.html', exhibitors=exhibitors)


# Approve
@app.route('/approve/<int:id>')
def approve(id):
    exhibitor = Exhibitor.query.get(id)
    exhibitor.status = 'approved'
    db.session.commit()
    return redirect('/admin')


# Add session
@app.route('/add_session/<int:exhibitor_id>', methods=['GET', 'POST'])
def add_session(exhibitor_id):
    if request.method == 'POST':
        session_obj = Session(
            title=request.form['title'],
            description=request.form['description'],
            exhibitor_id=exhibitor_id
        )

        db.session.add(session_obj)
        db.session.commit()

        return redirect('/admin')

    return render_template('add_session.html')


# Exhibitor page
@app.route('/exhibitor/<int:id>')
def exhibitor(id):
    exhibitor = Exhibitor.query.get(id)
    return render_template('exhibitor.html', exhibitor=exhibitor)


if __name__ == '__main__':
    app.run(debug=True)