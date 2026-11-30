"""Jalankan pengujian HTTP CRUD nyata memakai curl.exe.

Pengujian menggunakan SQLite sementara agar tidak mengubah database
PostgreSQL praktikan. Alembic tetap menjalankan migration yang sama.
"""

import argparse
import json
import os
import shutil
import subprocess
import tempfile
import textwrap
import threading
from pathlib import Path
from wsgiref.simple_server import WSGIRequestHandler, make_server

from alembic import command
from alembic.config import Config

from pyramid_mahasiswa import main as create_app
from pyramid_mahasiswa.scripts.initialize_db import main as seed_database

PROJECT_ROOT = Path(__file__).resolve().parents[2]


class QuietRequestHandler(WSGIRequestHandler):
    """Mencegah log server bercampur dengan keluaran hasil pengujian."""

    def log_message(self, format, *args):
        """Tidak mencetak access log server."""


def _curl(base_url, method, endpoint, payload=None, expected_status=200):
    """Kirim request HTTP lewat curl.exe dan validasi status/response JSON."""
    curl_url = f"{base_url}{endpoint}"
    command_summary = f"PS> curl.exe -X {method} {curl_url}"
    if payload is not None:
        command_summary += " [JSON payload]"
    print(command_summary)

    command_line = [
        "curl.exe",
        "--silent",
        "--show-error",
        "--request",
        method,
        f"{base_url}{endpoint}",
        "--write-out",
        "\nHTTP_STATUS:%{http_code}",
    ]
    if payload is not None:
        command_line.extend(
            [
                "--header",
                "Content-Type: application/json",
                "--data",
                json.dumps(payload),
            ]
        )

    completed = subprocess.run(
        command_line,
        check=False,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    if completed.returncode != 0:
        raise RuntimeError(completed.stderr.strip() or "curl request gagal")

    body_text, status_text = completed.stdout.rsplit("\nHTTP_STATUS:", 1)
    status_code = int(status_text.strip())
    try:
        response_body = json.loads(body_text) if body_text else None
    except json.JSONDecodeError as error:
        raise AssertionError(f"Respons bukan JSON: {body_text}") from error

    passed = status_code == expected_status
    if isinstance(response_body, list):
        body_summary = f"JSON array ({len(response_body)} records)"
    else:
        body_summary = json.dumps(
            response_body, ensure_ascii=False, separators=(",", ":")
        )
    result_summary = (
        f"HTTP_STATUS: {status_code} "
        f"[{'PASS' if passed else 'FAIL'}; expected {expected_status}] "
        f"| Response: {body_summary}"
    )
    for line in textwrap.wrap(result_summary, width=110):
        print(line)
    result = {
        "method": method,
        "endpoint": endpoint,
        "expected": expected_status,
        "status": status_code,
        "body": response_body,
        "passed": passed,
    }
    if not passed:
        raise AssertionError(
            f"{method} {endpoint}: expected {expected_status}, "
            f"received {status_code}: {body_text}"
        )
    return result


def _exercise_resource(base_url, resource):
    """Uji seluruh operasi CRUD dan validasi satu resource API."""
    if resource == "mahasiswa":
        initial_payload = {
            "nama": "Praktikan Pengujian",
            "nim": "999140061",
            "jurusan": "Teknik Informatika",
            "angkatan": 2024,
        }
        updated_payload = {
            **initial_payload,
            "nama": "Praktikan Pengujian Diperbarui",
        }
        invalid_payload = {
            "nama": "Data Tidak Valid",
            "nim": "999140062",
            "jurusan": "Teknik Informatika",
            "angkatan": 0,
        }
        duplicate_payload = {
            "nama": "NIM Duplikat",
            "nim": "124140061",
            "jurusan": "Teknik Informatika",
            "angkatan": 2024,
        }
        detail_seed_id = 1
    else:
        initial_payload = {
            "kode_mk": "IF9999",
            "nama_mk": "Matakuliah Pengujian API",
            "sks": 3,
            "semester": 6,
        }
        updated_payload = {
            **initial_payload,
            "nama_mk": "Matakuliah Pengujian API Diperbarui",
        }
        invalid_payload = {
            "kode_mk": "IF9998",
            "nama_mk": "Data Tidak Valid",
            "sks": 0,
            "semester": 6,
        }
        duplicate_payload = {
            "kode_mk": "IF2110",
            "nama_mk": "Kode Duplikat",
            "sks": 3,
            "semester": 4,
        }
        detail_seed_id = 1

    collection = f"/api/{resource}"
    results = []

    list_result = _curl(base_url, "GET", collection)
    assert isinstance(list_result["body"], list)
    assert len(list_result["body"]) >= 3
    results.append(list_result)

    results.append(
        _curl(base_url, "GET", f"{collection}/{detail_seed_id}")
    )

    results.append(
        _curl(
            base_url,
            "POST",
            collection,
            initial_payload,
            expected_status=201,
        )
    )
    created_id = results[-1]["body"]["id"]

    results.append(
        _curl(base_url, "GET", f"{collection}/{created_id}")
    )
    results.append(
        _curl(
            base_url,
            "PUT",
            f"{collection}/{created_id}",
            updated_payload,
        )
    )
    results.append(
        _curl(
            base_url,
            "DELETE",
            f"{collection}/{created_id}",
        )
    )
    results.append(
        _curl(
            base_url,
            "GET",
            f"{collection}/{created_id}",
            expected_status=404,
        )
    )
    results.append(
        _curl(
            base_url,
            "POST",
            collection,
            {"nama": "Field wajib tidak lengkap"},
            expected_status=400,
        )
    )
    results.append(
        _curl(
            base_url,
            "POST",
            collection,
            invalid_payload,
            expected_status=400,
        )
    )
    results.append(
        _curl(
            base_url,
            "POST",
            collection,
            duplicate_payload,
            expected_status=409,
        )
    )
    return results


def main():
    """Migrasikan SQLite sementara lalu uji API HTTP memakai curl.exe."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--resource",
        choices=("mahasiswa", "matakuliah"),
        help="Uji hanya satu resource (untuk screenshot per resource).",
    )
    args = parser.parse_args()
    if shutil.which("curl.exe") is None:
        raise RuntimeError("curl.exe tidak ditemukan di PATH.")

    previous_database_url = os.environ.get("DATABASE_URL")
    app = None
    server = None
    thread = None

    temporary_database = tempfile.TemporaryDirectory(
        prefix="pyramid-api-test-"
    )
    try:
        database_path = (
            Path(temporary_database.name) / "api-test.sqlite"
        ).as_posix()
        database_url = f"sqlite:///{database_path}"
        os.environ["DATABASE_URL"] = database_url

        alembic_config = Config(str(PROJECT_ROOT / "development.ini"))
        command.upgrade(alembic_config, "head")
        seed_database()

        app = create_app({}, **{"sqlalchemy.url": database_url})
        server = make_server(
            "127.0.0.1",
            0,
            app,
            handler_class=QuietRequestHandler,
        )
        thread = threading.Thread(
            target=server.serve_forever,
            name="pyramid-api-test-server",
            daemon=True,
        )
        thread.start()
        base_url = f"http://127.0.0.1:{server.server_port}"

        resources = (
            [args.resource]
            if args.resource
            else ["mahasiswa", "matakuliah"]
        )
        print("=== PENGUJIAN API MELALUI CURL.EXE ===")
        print("Database: SQLite sementara (migrasi Alembic aktual)\n")
        total_checks = 0
        for resource in resources:
            results = _exercise_resource(base_url, resource)
            total_checks += len(results)
            print(
                f"{resource.upper()}: {len(results)}/{len(results)} checks passed.\n"
            )

        print(f"ALL CHECKS PASSED: {total_checks}/{total_checks}")
        print("Catatan: pengujian ini tidak menggunakan PostgreSQL.")
    finally:
        if server is not None:
            server.shutdown()
            server.server_close()
        if thread is not None:
            thread.join(timeout=5)
        if app is not None:
            app.registry.db_session_factory.kw["bind"].dispose()
        temporary_database.cleanup()
        if previous_database_url is None:
            os.environ.pop("DATABASE_URL", None)
        else:
            os.environ["DATABASE_URL"] = previous_database_url


if __name__ == "__main__":
    main()
