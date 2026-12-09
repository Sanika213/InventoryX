
import os
from dotenv import load_dotenv
from flask_mysqldb import MySQL

load_dotenv()

mysql = MySQL()

def init_db(app):
    app.config["MYSQL_HOST"] = os.getenv("DB_HOST", "localhost")
    app.config["MYSQL_USER"] = os.getenv("DB_USER", "root")
    app.config["MYSQL_PASSWORD"] = os.getenv("DB_PASSWORD")
    app.config["MYSQL_DB"] = os.getenv("DB_NAME", "inventoryx_db")
    app.config["MYSQL_CURSORCLASS"] = "DictCursor"

    mysql.init_app(app)
    return mysql
