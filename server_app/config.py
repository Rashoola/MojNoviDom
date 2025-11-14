import os

BASE_DIR = os.path.abspath(os.path.dirname(__file__))

class Config:
    SQLALCHEMY_DATABASE_URI = 'sqlite:///' + os.path.join(BASE_DIR, 'udomime.db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SECRET_KEY = 'supersecretkey'

    MAIL_SERVER = 'smtp.gmail.com'
    MAIL_PORT = 587
    MAIL_USE_TLS = True
    MAIL_USERNAME = 'petartheartist@gmail.com'
    MAIL_PASSWORD = 'jawc rsso nuvy cxgx'  # use App Password
    MAIL_DEFAULT_SENDER = ('UdomiMe', 'petartheartist@gmail.com')

