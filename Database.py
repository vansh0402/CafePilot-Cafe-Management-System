import os
from pathlib import Path

import mysql.connector
from dotenv import load_dotenv


load_dotenv(Path(__file__).with_name(".env"), override=True)


def get_connection():
    connection = mysql.connector.connect(
        host=os.getenv("CAFE_DB_HOST", "localhost"),
        user=os.getenv("CAFE_DB_USER", "root"),
        password=os.getenv("CAFE_DB_PASSWORD"),
        database=os.getenv("CAFE_DB_NAME", "cafepilot"),
    )
    return connection
