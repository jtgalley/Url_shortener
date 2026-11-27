### I got this code from Google Gemini using the prompt in the README on how to 
### set up gunicorn in flask

# Binds the port 5000 to accept connects from any IP at that port
bind = "0.0.0.0:5000"

# Number of worker processes
workers = 5

# Module and Flask app variable name
wsgi_app = "app:app"

accesslog = "-"
errorlog = "-"


