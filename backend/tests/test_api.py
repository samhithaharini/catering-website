import asyncio
import sqlite3
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import httpx
from fastapi.testclient import TestClient

from feast_api import config, database
from feast_api.main import create_app
from feast_api.services import QuoteService


QUOTE = {
    "event_type": "wedding", "event_date": "2030-07-15", "guests": 25,
    "name": "Test Customer", "email": "qa@example.invalid", "notes": "QA test only",
}


class ApiTests(unittest.TestCase):
    def setUp(self):
        temp = self.enterContext(TemporaryDirectory())
        self.db = Path(temp) / "quotes.db"
        self.enterContext(patch.multiple(config, IS_VERCEL=False, OPENAI_API_KEY="", GEMINI_API_KEY="",
                                         CRON_SECRET="test-only", CORS_ORIGINS=["https://test.example"]))
        self.smtp = self.enterContext(patch.object(QuoteService, "smtp_settings", return_value=None))
        self.app = create_app(self.db)
        self.client = self.enterContext(TestClient(self.app))

    def test_routes_and_validation(self):
        self.assertEqual(self.client.get("/health").json(), {"status": "ok"})
        self.assertEqual(self.client.get("/api/quotes").headers["Allow"], "POST")
        self.assertEqual(self.client.get("/api/cron/notifications").status_code, 401)
        self.assertEqual(self.client.get("/api/cron/notifications", headers=[
            (b"Authorization", b"Bearer caf\xe9"),
        ]).status_code, 401)
        self.assertEqual(self.client.get("/api/cron/notifications", headers={
            "Authorization": "Bearer test-only",
        }).json(), {"processed": 0})
        self.assertEqual(self.client.post("/api/quotes", data={"wrong": "type"}).status_code, 415)
        self.assertEqual(self.client.post("/api/quotes", json={**QUOTE, "guests": 0}).status_code, 400)
        self.assertEqual(self.client.post("/api/quotes", json={**QUOTE, "website": "filled"}).status_code, 202)
        self.assertEqual(self.client.post("/api/chat", json={"message": "  "}).status_code, 400)
        self.assertIn("60", self.client.post("/api/chat", json={"message": "Daily menu prices"}).json()["reply"])

    def test_cors_and_rate_limit(self):
        headers = {"Origin": "https://test.example", "Access-Control-Request-Method": "POST"}
        self.assertEqual(self.client.options("/api/quotes", headers=headers).status_code, 200)
        self.assertEqual(self.client.options("/api/quotes", headers={
            **headers, "Origin": "https://unlisted.example",
        }).status_code, 400)
        with patch.object(config, "RATE_LIMIT", 1):
            self.assertEqual(self.client.post("/api/quotes", json=QUOTE).status_code, 201)
            self.assertIn("Retry-After", self.client.post("/api/quotes", json=QUOTE).headers)

    def test_body_limit_with_and_without_content_length(self):
        headers = {"Content-Type": "application/json"}
        response = self.client.post("/api/quotes", content=b"x" * 17000, headers=headers)
        self.assertEqual(response.status_code, 413)

        async def stream():
            yield b" " * 9000
            yield b" " * 9000

        async def submit():
            async with httpx.AsyncClient(transport=httpx.ASGITransport(app=self.app),
                                         base_url="http://test") as client:
                return await client.post("/api/chat", content=stream(), headers=headers)

        self.assertEqual(asyncio.run(submit()).status_code, 413)

    def test_notification_failure_does_not_lose_saved_quote(self):
        with patch.object(config, "IS_VERCEL", True), patch.object(
            QuoteService, "send_notification_for_quote", side_effect=sqlite3.OperationalError("test failure")
        ):
            response = self.client.post("/api/quotes", json=QUOTE)
        self.assertEqual(response.status_code, 201)
        with database.connect_database(self.db) as conn:
            self.assertEqual(conn.execute("SELECT COUNT(*) FROM quotes").fetchone()[0], 1)
            self.assertEqual(conn.execute("SELECT COUNT(*) FROM notification_outbox").fetchone()[0], 1)

    def test_notification_claim_and_backoff(self):
        quote_id = self.client.post("/api/quotes", json=QUOTE).json()["id"]
        self.smtp.return_value = {"test": True}
        service = QuoteService(self.db)
        with patch.object(service, "deliver_notification", side_effect=OSError("test")) as delivery:
            self.assertFalse(service.send_notification_for_quote(quote_id))
            self.assertEqual(service.process_pending_notifications(), 0)
            delivery.assert_called_once()

        with database.connect_database(self.db) as conn:
            row = conn.execute("SELECT attempts, sent_at FROM notification_outbox").fetchone()
            self.assertEqual(tuple(row), (1, None))
            conn.execute("UPDATE notification_outbox SET next_attempt_at='2000-01-01'")
        with patch.object(QuoteService, "deliver_notification") as delivery, ThreadPoolExecutor(4) as pool:
            list(pool.map(lambda _: service.send_notification_for_quote(quote_id), range(4)))
            delivery.assert_called_once()

    def test_smtp_notification_uses_verified_tls(self):
        settings = dict(host="smtp.example.invalid", port=587, user="test", password="test",
                        recipient="orders@example.invalid", sender="qa@example.invalid", starttls=True, ssl=False)
        quote = {**QUOTE, "id": 1}
        with patch("feast_api.services.smtplib.SMTP") as smtp:
            QuoteService.deliver_notification(settings, quote)
        session = smtp.return_value.__enter__.return_value
        self.assertTrue(session.starttls.call_args.kwargs["context"].check_hostname)
        self.assertEqual(session.send_message.call_args.args[0]["To"], settings["recipient"])

    def test_health_reports_database_failure(self):
        with patch.object(database, "connect_database", side_effect=sqlite3.OperationalError("test")):
            self.assertEqual(self.client.get("/health").status_code, 503)

    def test_vercel_requires_postgresql_configuration(self):
        with patch.multiple(config, IS_VERCEL=True, DATABASE_URL="local.db"):
            with self.assertRaisesRegex(RuntimeError, "must point to PostgreSQL"):
                create_app()

    def test_quote_preserves_punctuation_and_rejects_extra_fields(self):
        payload = {**QUOTE, "name": "QA O'Connor", "notes": "Guest requested <vegetarian> meals."}
        self.assertEqual(self.client.post("/api/quotes", json={**payload, "status": "booked"}).status_code, 400)
        self.assertEqual(self.client.post("/api/quotes", json=payload).status_code, 201)
        with database.connect_database(self.db) as conn:
            row = conn.execute("SELECT name, notes, status FROM quotes").fetchone()
            self.assertEqual(tuple(row), (payload["name"], payload["notes"], "new"))

    def test_concurrent_sqlite_initialization(self):
        path = self.db.with_name("concurrent.db")
        with ThreadPoolExecutor(4) as pool:
            list(pool.map(database.initialize_database, [path] * 4))
        with database.connect_database(path) as conn:
            self.assertEqual(conn.execute("SELECT COUNT(*) FROM schema_migrations").fetchone()[0], 2)


if __name__ == "__main__":
    unittest.main()
