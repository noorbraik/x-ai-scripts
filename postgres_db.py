import subprocess
import psycopg2
from psycopg2 import sql
from typing import List, Tuple
from loguru import logger
from config import PG_DB, PG_HOST, PG_PORT, PG_USER, PASSWORD


class PostgresDB:
    def __init__(self):
        self.connection_params = {
            "host": PG_HOST,
            "port": PG_PORT,
            "database": PG_DB,
            "user": PG_USER,
            "password": PASSWORD,
        }
        self.connection = None
        self.cursor = None
        self.connect()

    def connect(self) -> bool:
        try:
            self.connection = psycopg2.connect(**self.connection_params)
            self.cursor = self.connection.cursor()
            logger.info("Connected to database successfully")
            return True
        except psycopg2.OperationalError as e:
            logger.error(f"Connection error: {e}")
            return False
        except Exception as e:
            logger.error(f"Unexpected connection error: {e}")
            return False

    def disconnect(self) -> None:
        """Close database connection and cursor."""
        try:
            if self.cursor:
                self.cursor.close()
            if self.connection:
                self.connection.close()
            logger.info("Connection closed")
        except Exception as e:
            logger.error(f"Error closing connection: {e}")

    def safe_execute(self, query: str, params=None, fetch: bool = False):
        """Execute query safely with rollback on error."""
        try:
            self.cursor.execute(query, params or ())
            if fetch:
                return self.cursor.fetchall()
            else:
                self.connection.commit()
                return True
        except Exception as e:
            self.connection.rollback()  # reset bad transaction
            logger.error(f"SQL execution failed: {e}")
            return [] if fetch else False

    # ---------------- FETCH POSTS ----------------
    def get_posts(self, limit: int = 20, offset: int = 0) -> List[Tuple]:
        query = """
                SELECT id, video
                FROM (SELECT DISTINCT post_id, RANDOM() as rd \
                      FROM post_embeddings_v4 \
                      ORDER BY rd \
                          LIMIT %s \
                      OFFSET %s) random_posts
                         INNER JOIN posts p ON p.id = random_posts.post_id; \
                """
        return self.safe_execute(query, (limit, offset), fetch=True)


    def get_signed_posts(self, limit: int = 20) -> Tuple[int, str]:
        post_id, signed_video = 0, ""
        posts = self.get_posts(limit)

        for post in posts:
            post_id, video = post
            signed_video = self.sign_video_url(video)
            print(f"ID: {post_id}, Video: {signed_video}")

        return post_id, signed_video

    # ---------------- SIGN URL ----------------
    @staticmethod
    def sign_video_url(video_url: str, base_url: str = "https://prod-assets.redzapp.net/") -> str:
        try:
            full_url = f"{base_url}{video_url}"
            result = subprocess.run(
                ["python3", "sign_videos.py", full_url],
                capture_output=True,
                text=True,
                check=True,
            )
            signed_url = result.stdout.strip()
            return signed_url if signed_url else video_url
        except subprocess.CalledProcessError as e:
            logger.error(f"Error signing URL {video_url}: {e}")
            return video_url
        except FileNotFoundError:
            logger.error("Signing script 'sign_videos.py' not found")
            return video_url
        except Exception as e:
            logger.error(f"Unexpected error signing URL {video_url}: {e}")
            return video_url



    def insert_batch_to_db(self, posts):
        """Insert batch into post_categories as not_processed if missing"""
        for post_id, _ in posts:
            try:
                query = """
                        INSERT INTO post_categories (post_id, category, status, exception, created_at, updated_at)
                        VALUES (%s, '', 'UNPROCESSED', '', NOW(), NOW()) ON CONFLICT (post_id) DO NOTHING; \
                        """
                self.cursor.execute(query, (post_id,))
            except Exception as e:
                error_msg = str(e)[:250]
                query = """
                        INSERT INTO post_categories (post_id, category, status, exception, created_at, updated_at)
                        VALUES (%s, '', 'FAILED', %s, NOW(), NOW()) ON CONFLICT (post_id) DO \
                        UPDATE \
                            SET status = 'FAILED', \
                            exception = EXCLUDED.exception, \
                            updated_at = NOW(); \
                        """
                self.cursor.execute(query, (post_id, error_msg))
        self.connection.commit()

    def update_post_status(self, post_id: int, category: str, status: str, exception: str = ""):
        """Update result into post_categories table"""
        try:
            # ensure category and exception fit column sizes
            category = (category or "").strip()
            exception = (exception or "").strip()

            if len(category) > 300:
                category = category[:297] + "..."
            if len(exception) > 255:
                exception = exception[:252] + "..."

            query = """
                    UPDATE post_categories
                    SET category   = %s,
                        status     = %s,
                        exception  = %s,
                        updated_at = NOW()
                    WHERE post_id = %s; \
                    """
            self.cursor.execute(query, (category, status, exception, post_id))
            self.connection.commit()
        except Exception as e:
            error_msg = f"DB update failed: {str(e)}"[:250]
            query = """
                    UPDATE post_categories
                    SET status     = 'FAILED',
                        exception  = %s,
                        updated_at = NOW()
                    WHERE post_id = %s; \
                    """
            self.cursor.execute(query, (error_msg, post_id))
            self.connection.commit()

    def get_batch_posts(self, offset: int, limit: int = 10):
        """Fetch a batch of posts starting at offset"""
        query = """
                SELECT p.id, p.video
                FROM posts p
                ORDER BY p.id ASC
                    LIMIT %s \
                OFFSET %s; \
                """
        self.cursor.execute(query, (limit, offset))
        return self.cursor.fetchall()

    def get_unprocessed_in_batch(self, posts):
        """Return only posts from batch that are not success"""
        unprocessed = []
        for post_id, video in posts:
            self.cursor.execute(
                "SELECT status FROM post_categories WHERE post_id = %s", (post_id,)
            )
            row = self.cursor.fetchone()
            if not row or row[0] != "SUCCESS":
                unprocessed.append((post_id, video))
        return unprocessed
