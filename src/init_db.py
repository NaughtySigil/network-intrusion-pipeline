import pandas as pd
from pathlib import Path
from sqlalchemy import text, inspect

from db_connection import engine
from logger import logger

# Locate transformed dataset
project_root = Path(__file__).resolve().parent.parent

file_path = (
    project_root / "data/processed/network_transformed.csv"
)


def initialize_database():

    logger.info("Database initialization started.")

    try:
        with engine.begin() as connection:

            
            if inspect(connection).has_table("network_traffic"):

                logger.info("Table already exists. Initialization skipped.")
                return

            
            df = pd.read_csv(file_path)

            
            df.head(0).to_sql(
                name="network_traffic",
                con=connection,
                if_exists="fail",
                index=False
            )

            
            connection.execute(text("""
                ALTER TABLE network_traffic
                ADD PRIMARY KEY (id);
            """))

            
            connection.execute(text("""
                ALTER TABLE network_traffic
                ALTER COLUMN label SET NOT NULL,
                ADD CONSTRAINT valid_label
                CHECK (label IN (0, 1));
            """))

        logger.info("Database initialization successful.")

    except Exception:
        logger.exception("Database initialization failed.")
        raise


if __name__ == "__main__":

    initialize_database()