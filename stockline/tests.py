import io
import json
import logging
from unittest import mock

from django.core.exceptions import ImproperlyConfigured
from django.db import OperationalError
from django.test import SimpleTestCase, TestCase

from stockline.env import env_bool, env_int, env_list, env_str
from stockline.middleware import RequestIDFilter, request_id_var


class HealthTests(TestCase):
    def test_live_responds_ok(self):
        response = self.client.get("/health/live")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"status": "ok"})

    def test_ready_ok_when_database_answers(self):
        response = self.client.get("/health/ready")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["checks"]["database"], "ok")

    def test_ready_503_when_database_fails(self):
        with mock.patch(
            "stockline.health.connection.cursor", side_effect=OperationalError("connection refused")
        ):
            with self.assertLogs("stockline.health", level="WARNING"):
                response = self.client.get("/health/ready")
        self.assertEqual(response.status_code, 503)
        self.assertEqual(response.json()["checks"]["database"], "error")

    def test_live_does_not_touch_database(self):
        with self.assertNumQueries(0):
            self.client.get("/health/live")

    def test_health_only_accepts_get(self):
        self.assertEqual(self.client.post("/health/live").status_code, 405)


class RequestIDTests(TestCase):
    def test_generates_request_id_when_missing(self):
        response = self.client.get("/health/live")
        self.assertRegex(response["X-Request-ID"], r"^[0-9a-f]{32}$")

    def test_propagates_valid_incoming_request_id(self):
        response = self.client.get("/health/live", headers={"X-Request-ID": "abc-123"})
        self.assertEqual(response["X-Request-ID"], "abc-123")

    def test_replaces_unsafe_incoming_request_id(self):
        response = self.client.get(
            "/health/live", headers={"X-Request-ID": "x\nfake log line"}
        )
        self.assertRegex(response["X-Request-ID"], r"^[0-9a-f]{32}$")

    def test_access_log_has_required_fields(self):
        with self.assertLogs("stockline.request", level="INFO") as logs:
            response = self.client.get("/health/live")
        record = logs.records[0]
        self.assertEqual(record.getMessage(), "request completed")
        self.assertEqual(record.path, "/health/live")
        self.assertEqual(record.status_code, 200)
        self.assertEqual(record.request_id, response["X-Request-ID"])

    def test_filter_adds_request_id_outside_requests(self):
        record = logging.LogRecord("x", logging.INFO, __file__, 1, "msg", None, None)
        RequestIDFilter().filter(record)
        self.assertEqual(record.request_id, "-")

    def test_filter_uses_current_request_id(self):
        token = request_id_var.set("req-42")
        try:
            record = logging.LogRecord("x", logging.INFO, __file__, 1, "msg", None, None)
            RequestIDFilter().filter(record)
        finally:
            request_id_var.reset(token)
        self.assertEqual(record.request_id, "req-42")


class JsonLoggingTests(TestCase):
    """Comprueba la salida real del handler de stdout configurado en LOGGING."""

    def capture(self, func):
        handler = next(
            h for h in logging.getLogger().handlers if isinstance(h, logging.StreamHandler)
        )
        buffer = io.StringIO()
        original = handler.setStream(buffer)
        try:
            func()
        finally:
            handler.setStream(original)
        return [json.loads(line) for line in buffer.getvalue().splitlines()]

    def test_access_log_is_one_json_line_with_required_fields(self):
        lines = self.capture(
            lambda: self.client.get("/health/live", headers={"X-Request-ID": "req-1"})
        )
        self.assertEqual(len(lines), 1)
        line = lines[0]
        self.assertEqual(line["level"], "INFO")
        self.assertEqual(line["message"], "request completed")
        self.assertEqual(line["path"], "/health/live")
        self.assertEqual(line["status_code"], 200)
        self.assertEqual(line["request_id"], "req-1")
        self.assertIn("timestamp", line)

    def test_server_error_logs_traceback_with_same_request_id(self):
        with mock.patch("stockline.health.JsonResponse", side_effect=RuntimeError("boom")):
            self.client.raise_request_exception = False
            lines = self.capture(
                lambda: self.client.get("/health/live", headers={"X-Request-ID": "req-500"})
            )
        error = next(line for line in lines if line["level"] == "ERROR")
        access = next(line for line in lines if line["logger"] == "stockline.request")
        self.assertEqual(error["request_id"], "req-500")
        self.assertIn("RuntimeError: boom", error["exc_info"])
        self.assertEqual(access["status_code"], 500)
        self.assertNotIn("request", error)

    def test_handled_error_response_is_logged_once_with_request_id(self):
        with mock.patch(
            "stockline.health.connection.cursor", side_effect=OperationalError("refused")
        ):
            lines = self.capture(
                lambda: self.client.get("/health/ready", headers={"X-Request-ID": "req-503"})
            )
        self.assertEqual([line["logger"] for line in lines], ["stockline.health", "stockline.request"])
        self.assertTrue(all(line["request_id"] == "req-503" for line in lines))


class EnvTests(SimpleTestCase):
    def test_required_variable_missing_raises(self):
        with mock.patch.dict("os.environ", {}, clear=True):
            with self.assertRaises(ImproperlyConfigured):
                env_str("DJANGO_SECRET_KEY", required=True)

    def test_bool_defaults_to_false_and_parses_values(self):
        with mock.patch.dict("os.environ", {}, clear=True):
            self.assertFalse(env_bool("DJANGO_DEBUG"))
        with mock.patch.dict("os.environ", {"DJANGO_DEBUG": "True"}):
            self.assertTrue(env_bool("DJANGO_DEBUG"))

    def test_bool_rejects_ambiguous_values(self):
        with mock.patch.dict("os.environ", {"DJANGO_DEBUG": "maybe"}):
            with self.assertRaises(ImproperlyConfigured):
                env_bool("DJANGO_DEBUG")

    def test_list_splits_and_trims(self):
        with mock.patch.dict("os.environ", {"HOSTS": " a.com, ,b.com "}):
            self.assertEqual(env_list("HOSTS"), ["a.com", "b.com"])

    def test_int_rejects_garbage(self):
        with mock.patch.dict("os.environ", {"N": "diez"}):
            with self.assertRaises(ImproperlyConfigured):
                env_int("N", default=1)
