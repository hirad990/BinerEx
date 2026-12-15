"""SQLite connection and transaction context managers."""
import sqlite3
from contextlib import contextmanager
@contextmanager
def connect(path=":memory:",**options):
    connection=sqlite3.connect(path,**options); connection.row_factory=sqlite3.Row
    try: yield connection
    finally: connection.close()
@contextmanager
def transaction(connection):
    try:
        connection.execute("BEGIN"); yield connection
    except Exception:
        connection.rollback(); raise
    else: connection.commit()
