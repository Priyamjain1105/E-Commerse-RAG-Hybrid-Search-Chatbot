from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_login import LoginManager
from flask_bcrypt import Bcrypt

db = SQLAlchemy()
login_manager = LoginManager() 
bcrypt = Bcrypt()

def create_app():
    app = Flask(__name__, template_folder='templates')
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///./blueprints.db'
    app.config['SECRET_KEY'] = 'some-secret-key'
    
    db.init_app(app)
    login_manager.init_app(app)
    bcrypt.init_app(app)
    
    #import and register all blueprints
    from blueprintapp.blueprints.core.routes import core
    from blueprintapp.blueprints.todos.routes import todos
    from blueprintapp.blueprints.people.routes import people
    from blueprintapp.blueprints.users.routes import users
    
    from blueprintapp.blueprints.users.models import User
    
    @login_manager.user_loader
    def load_user(uid):
        return User.query.get(uid)
    

    app.register_blueprint(core, url_prefix='/')
    app.register_blueprint(todos, url_prefix='/todos')
    app.register_blueprint(people, url_prefix='/people')
    app.register_blueprint(users, url_prefix='/users')
    
    migrate = Migrate(app,db)
    
    return app
    