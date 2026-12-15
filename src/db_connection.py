import os 
from pathlib import Path
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL

project_root = Path(__file__).resolve().parent.parent

load_dotenv(project_root / ".env")

database_url = URL.create(
    drivername="postgresql+psycopg2",
    username=os.getenv("POSTGRES_USER"),
    password=os.getenv("POSTGRES_PASSWORD"),
    host=os.getenv("POSTGRES_HOST"),
    port=int(os.getenv("POSTGRES_PORT", "5433")),
    database=os.getenv("POSTGRES_DB")
)


engine = create_engine(database_url)

if __name__ == "__main__":

    try:
        with engine.connect() as connection:

            result = connection.execute(
                text("SELECT current_database();")
            )

            print("Database connection successful!")
            print("Connected to:", result.scalar())

    except Exception as error:
        print("Database connection failed.")
        print(error)
        raise