from flask import Flask

# Creates a Flask Application stored in the variable app
app = Flask(__name__)

app.config['SECRET_KEY'] = 'your-development-secret-key'

# Imports Routes, which is a module for directing through the website urls
from app import routes