from flask import Flask
from .config import Config
from .extensions import db
from .extensions import jwt
from .extensions import migrate

app = Flask(__name__)

app.config.from_object(Config)

db.init_app(app)
jwt.init_app(app)
migrate.init_app(app, db)

from app import models
from app import routes