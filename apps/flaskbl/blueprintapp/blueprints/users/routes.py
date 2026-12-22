from flask import request, render_template, redirect, url_for, Blueprint

from blueprintapp.app import db, bcrypt
from blueprintapp.blueprints.users.models import User, Note
from flask_login import login_user, logout_user, current_user, login_required


users = Blueprint('users', __name__, template_folder = 'templates')

"""
@users.route('/')
def index():
    todos = User.query.all()
    return render_template('todos/index.html' , todos = todos)


@users.route('/create', methods = ['GET','POST'])
def create():
    if request.method == 'GET':
        return render_template('todos/create.html')
    elif request.method == 'POST':
        title = request.form.get('title')
        description = request.form.get('description')
        done = True if 'done' in request.form.keys() else False
        
        description = description if description != ''else None
        todo = Todo(title= title, description=description, done = done)
        
        db.session.add(todo)
        db.session.commit()
        
        return redirect(url_for('todos.index'))
"""
    
@users.route('/')
def index():
    return render_template('users/index.html')

@users.route('/signup', methods=['GET','POST'])
def signup():
    if request.method == 'GET':
        return render_template('users/signup.html')
    elif request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')

        hashed_password = bcrypt.generate_password_hash(password)
        user = User(username =username, password=hashed_password)
        db.session.add(user)
        db.session.commit()
        
        return redirect(url_for('users.index'))

@users.route('/login',methods = ['GET','POST'])
def login():
    if request.method == 'GET':
        return render_template('users/login.html')
    elif request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')

        
        user = User.query.filter(User.username == username).first()
        
        if bcrypt.check_password_hash(user.password,password):
            login_user(user)
            return redirect(url_for('users.index'))
        else:
            return 'Failed'

@users.route('/logout')
def logout():
    logout_user()
    return redirect(url_for('index'))

@users.route('/new_note',methods = ['GET','POST'])
@login_required
def new_note():
    if request.method == 'GET':
        return render_template('users/note.html')
    elif request.method == 'POST':
        print("got request")
        note = request.form.get('note')
        new_note = Note(content=note, user_id=current_user.uid)
        db.session.add(new_note)
        db.session.commit()
        #flash('Note added successfully!', 'success')
        return redirect(url_for('users.show_notes'))
        
@users.route("/show_notes")
def show_notes():
        user_notes = Note.query.filter_by(user_id=current_user.uid).all()
        notes_html = "<ul>"
        for n in user_notes:
            notes_html += f"<li>{n.content}</li>"
        notes_html += "</ul>"

        return f"""
            <a href="/">Home</a> 

            <a href="/logout">logout</a>
            <p>Note added successfully!</p>
            {notes_html}
            <a href="/new_note">Add another note</a> <br>
            
            
            
        """