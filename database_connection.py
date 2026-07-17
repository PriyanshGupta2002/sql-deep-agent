from sqlalchemy import create_engine
from sqlalchemy.engine import Engine
from sqlalchemy.exc import SQLAlchemyError


class DatabaseConnection:
    def __init__(self):
        self.engine: Engine | None = None

    def connect(self, connection_string: str):
        try:
            engine = create_engine(
                connection_string,
                pool_pre_ping=True,
                pool_recycle=3600,
            )

            with engine.connect():
                pass

            self.engine = engine

        except SQLAlchemyError as e:
            raise Exception(f"Database connection failed: {e}")

    def get_engine(self) -> Engine:
        if self.engine is None:
            raise Exception("No database connected.")

        return self.engine


db = DatabaseConnection()
