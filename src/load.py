import pandas as pd
from pathlib import Path
from sqlalchemy import text, MetaData, Table
from sqlalchemy.dialects.postgresql import insert

from db_connection import engine
from logger import logger

# Locate transformed dataset
project_root = Path(__file__).resolve().parent.parent

file_path = (
    project_root / "data/processed/network_transformed.csv"
)


def load_data():

    logger.info("Data ingestion started.")

    try:

        
        df = pd.read_csv(file_path)

        logger.info(f"Records received: {len(df)}")
        logger.info(f"Columns received: {len(df.columns)}")

        # Validate dataset
        if df.shape != (30000, 50):
            raise ValueError("Unexpected dataset dimensions.")

        if df.isnull().any().any():
            raise ValueError("Missing values detected.")

        if not df["id"].is_unique:
            raise ValueError("Duplicate record IDs detected.")

        with engine.begin() as connection:

            
            metadata = MetaData()

            traffic_table = Table(
                "network_traffic",
                metadata,
                autoload_with=connection
            )

            
            records = df.to_dict(orient="records")

            inserted_records = 0
            batch_size = 1000

            
            for start in range(0, len(records), batch_size):

                batch = records[start:start + batch_size]

                statement = insert(traffic_table).values(batch)

                statement = statement.on_conflict_do_nothing(
                    index_elements=["id"]
                )

                result = connection.execute(statement)

                inserted_records += result.rowcount

            
            total_records = connection.execute(
                text("SELECT COUNT(*) FROM network_traffic;")
            ).scalar()

            skipped_records = len(df) - inserted_records

        logger.info(f"New records inserted: {inserted_records}")
        logger.info(f"Existing records skipped: {skipped_records}")
        logger.info(f"Total database records: {total_records}")

        logger.info("Data ingestion completed successfully.")

    except Exception:

        logger.exception("Data ingestion failed.")

        raise


if __name__ == "__main__":

    load_data()