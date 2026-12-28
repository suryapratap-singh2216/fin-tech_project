import psycopg
import os
from dotenv import load_dotenv

load_dotenv()


def get_connection():
    return psycopg.connect(
        dbname=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        host=os.getenv("DB_HOST"),
        port=os.getenv("DB_PORT")
    )



if __name__ == "__main__":

    with get_connection() as conn:
        with conn.cursor() as cursor:

            cursor.execute("SELECT current_database()")
            database = cursor.fetchone()[0]

            print("Connected database:", database)

            if database != "fin-tech_db":
                raise ValueError("Incorrect database connected")

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS public.sentiment_history (
                    id SERIAL PRIMARY KEY,
                    news TEXT NOT NULL,
                    ml_sentiment VARCHAR(20),
                    finbert_sentiment VARCHAR(20),
                    confidence DOUBLE PRECISION,
                    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
                )
            """)

    print("Table created successfully!")



def save_prediction(news, ml, finbert, confidence):

    with get_connection() as conn:
        with conn.cursor() as cursor:

            cursor.execute("""
                INSERT INTO public.sentiment_history
                (news, ml_sentiment,
                 finbert_sentiment, confidence)
                VALUES (%s, %s, %s, %s)
            """, (news, ml, finbert, confidence))

def get_history():

    from psycopg.rows import dict_row

    with get_connection() as conn:
        with conn.cursor(row_factory=dict_row) as cursor:

            cursor.execute("""
                SELECT * FROM public.sentiment_history
                ORDER BY created_at DESC
                LIMIT 100
            """)

            return cursor.fetchall()