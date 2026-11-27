import sqlalchemy as sa
from sqlalchemy.orm import session, DeclarativeBase, sessionmaker, mapped_column
from sqlalchemy import Integer, String, ForeignKey
import os

# Basedir is the path to the app folder
basedir = os.path.abspath(os.path.dirname(__file__))
# Attaches the database file name to the basedir path to the folder
database_path_urls = os.path.join(basedir, 'short_urls.sqlite')
database_path_logins = os.path.join(basedir, 'logins.sqlite')

# Sets up the ablity to interact (add, delete, update data) in the linked database file 
db_urls = sa.create_engine(f"sqlite:///{database_path_urls}")
db_logins = sa.create_engine(f"sqlite:///{database_path_logins}")

# Session is a temporary workspaces to make changes to database
db_session_urls = sessionmaker(bind=db_urls)
db_session_logins = sessionmaker(bind=db_logins)

# Creates a default base class to be inherited from so I can use python code to write to database.
class Base(DeclarativeBase):
    pass

class Logins(Base):
    __tablename__ = 'logins'
    # ID is the first column so every url has a unique number for every entry
    id = mapped_column(Integer, primary_key=True)
    # Usernames should be 20 chars or less, not empty and unique
    user_name = mapped_column(String(20), nullable=False, unique=True)
    # Passwords only need to be a string, not empty
    password = mapped_column(String, nullable=False)

class Urls(Base):
    # Sets the name of my database table to urls
    __tablename__ = 'urls'
    # User Id which maps to every link they create, foreignkey ensures that the link is uniquely tied to them
    user_id = mapped_column(Integer, ForeignKey('logins.id'), nullable=False)
    # ID is the first column so every url has a unique number for every entry
    id = mapped_column(Integer, primary_key=True)
    # short url, max length is 50 chars and have to be both unique and cant be emopty
    short_url = mapped_column(String(50), nullable=False, unique=True)
    # Orginial user input: has to be a string and cannot be empty
    original_url = mapped_column(String, nullable=False)



# This creates the tables from all the Base models
Base.metadata.create_all(db_urls)
Base.metadata.create_all(db_logins)


