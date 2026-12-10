from flask import render_template, request, flash, redirect, url_for, session
from app import app
from app.models import Urls, db_session_urls, Logins, db_session_logins
import random, string

# =========================== Create Account =============================
@app.route('/create_account', methods=['POST', 'GET'])
def create_account():
    # If the user requests to sends a form into my webpage aka "POST"
    if request.method == "POST":
        # Takes the username and password from user
        user_name = request.form['user_name']
        password = request.form['password']

        with db_session_logins() as db_session:
            # Finds row in database table with the username match
            entry = db_session.query(Logins).filter(
                Logins.user_name == user_name
            ).first()

            # If the user enters a user name that already exists, this will throw
            if entry:
                flash('User name already exists. Please try again.')
                return redirect(url_for('create_account'))

            # Creates a new login object with the login input and output 
            new_entry = Logins(
                user_name=user_name,
                password=password
            )

        # Uses current session workspace to interact with database
        with db_session_logins() as db_session:
            # prepares the the new entry to be commited to the database 
            db_session.add(new_entry)
            db_session.commit() # Commits entry to the database

            # Makes sure that user is logged in once account is created
            session['user_id'] = new_entry.id
            session['user_name'] = new_entry.user_name

            flash(f'Account Successfully Created') # Used to show message on the website, this outputs the link to be copied
            return redirect(url_for('main')) # Redirects the browser to the main page where they can use the shortener
            
    # Returns the original webpage
    return render_template('create_account.html')


# =========================== LOGIN SCREEN =============================
@app.route('/', methods=['POST', 'GET'])
def login():
    # If the user requests to sends a form into my webpage aka "POST"
    if request.method == "POST":
        # Takes the username and password from user
        user_name = request.form['user_name']
        password = request.form['password']

        with db_session_logins() as db_session:

            # Creates an Login object with both he username and password
            entry = db_session.query(Logins).filter(
                Logins.user_name == user_name,
                Logins.password == password
            ).first()

            # If the user enters a user name that exists and password matches
            if entry:
                # This remembers those who log in 
                session['user_id'] = entry.id
                session['user_name'] = entry.user_name
                # On screen message confirming login
                flash('Login Successful')

                return redirect(url_for('main'))
            
            # If password or username is not found or incorrect
            else:
                flash('Username or Password is invalid. Try Again.')
                return redirect(url_for('login'))
            
    # Returns the original webpage
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out.')
    return redirect(url_for('login'))


# ================================== MAIN PAGE =============================================
# Main page where the user sees their urls and can create new urls to be shortened
@app.route('/main', methods=['POST', 'GET'])
def main():

    # if not logged in redirects user to login screen 
    if 'user_id' not in session:
        flash('Please log in first.')
        return redirect(url_for('login'))
    
    # If the user requests to sends a form into my webpage aka "POST"
    if request.method == "POST":

        # Stores the long url user input 
        original_url = request.form['original_url']

        # Creates a short url of 6 random letter/number combinations
        short_url = ''.join(random.choices(string.ascii_letters + string.digits, k=6))

        # Uses current session workspace to interact with database
        with db_session_urls() as db_session:


            # Finds row in database table with the short url code 
            entry = db_session.query(Urls).filter(
                Urls.short_url == short_url
            ).first()


            # If entry for the short URL already exists then redirect
            if entry:
                flash('Short URL already exists. Please try again.')
                return redirect(url_for('main'))

            # Creates a new url object with the url input and output 
            new_entry = Urls(
                short_url=short_url,
                original_url=original_url,
                user_id=session['user_id']
            )


         # Uses current session workspace to interact with database
        with db_session_urls() as db_session:
            # prepares the the new entry to be commited to the database 
            db_session.add(new_entry)
            db_session.commit() # Commits entry to the database
            flash(f'{request.url_root}{short_url}') # Used to show message on the website, this outputs the link to be copied
            
            return redirect(url_for('main')) # Redirects the browser to the default url

    # Gets all the user's urls and displays them for the logged in user
    with db_session_urls() as db_session:
        # finds the user id in the database
        user_urls = db_session.query(Urls).filter(
            Urls.user_id == session['user_id']
        ).all()            
        # Renders the urls to the table
        return render_template('main.html', urls=user_urls)
    # 
    return render_template('main.html', urls=user_urls)



# Connects the new short link to the longer link kept in the database
@app.route("/<short_url>", methods=['GET'])
def jump(short_url):
    with db_session_urls() as db_session:
        # Searches database for the short url
        entry = db_session.query(Urls).filter(Urls.short_url == short_url).first()
        # If the short url is found redirect to the original link, using 302 status code
        if entry:
            return redirect(entry.original_url, code=302)
        # If not found, render index page
        else:
            return render_template('main.html')
