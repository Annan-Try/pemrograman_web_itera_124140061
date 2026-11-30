"""Controller CRUD JSON untuk resource mahasiswa."""

from pyramid.response import Response
from pyramid.view import view_config
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from pyramid_mahasiswa.models import Mahasiswa

_REQUIRED_FIELDS = ("nama", "nim", "jurusan", "angkatan")


def _response(data, status=200):
    """Membuat respons JSON dengan status HTTP yang diberikan."""
    return Response(json_body=data, status=status)


def _session_for(request):
    """Membuka sesi database dan menjadwalkan penutupannya setelah request."""
    session = request.registry.db_session_factory()
    request.add_finished_callback(lambda _request: session.close())
    return session


def _parse_payload(request):
    """Memvalidasi body JSON dan mengembalikan data atau pesan kesalahan."""
    try:
        payload = request.json_body
    except (ValueError, UnicodeDecodeError):
        return None, "Body harus berupa JSON yang valid."

    if not isinstance(payload, dict):
        return None, "Body JSON harus berupa object."

    missing = [field for field in _REQUIRED_FIELDS if field not in payload]
    if missing:
        return None, f"Field wajib belum diisi: {', '.join(missing)}."

    for field in ("nama", "nim", "jurusan"):
        if not isinstance(payload[field], str) or not payload[field].strip():
            return None, f"Field {field} harus berupa teks dan tidak boleh kosong."

    angkatan = payload["angkatan"]
    if isinstance(angkatan, bool) or not isinstance(angkatan, int):
        return None, "Field angkatan harus berupa bilangan bulat."
    if angkatan <= 0:
        return None, "Field angkatan harus lebih besar dari nol."

    return {
        "nama": payload["nama"].strip(),
        "nim": payload["nim"].strip(),
        "jurusan": payload["jurusan"].strip(),
        "angkatan": angkatan,
    }, None


@view_config(route_name="mahasiswa_list")
def list_mahasiswa(request):
    """Mengembalikan seluruh data mahasiswa."""
    session = _session_for(request)
    records = session.scalars(select(Mahasiswa).order_by(Mahasiswa.id)).all()
    return _response([record.to_dict() for record in records])


@view_config(route_name="mahasiswa_detail")
def get_mahasiswa(request):
    """Mengembalikan detail mahasiswa berdasarkan ID atau 404."""
    session = _session_for(request)
    record = session.get(Mahasiswa, int(request.matchdict["id"]))
    if record is None:
        return _response({"error": "Mahasiswa tidak ditemukan."}, 404)
    return _response(record.to_dict())


@view_config(route_name="mahasiswa_create")
def create_mahasiswa(request):
    """Memvalidasi dan menyimpan data mahasiswa baru."""
    data, error = _parse_payload(request)
    if error:
        return _response({"error": error}, 400)
    if data is None:
        return _response({"error": "Payload tidak valid."}, 400)

    session = _session_for(request)
    record = Mahasiswa(**data)
    session.add(record)
    try:
        session.commit()
    except IntegrityError:
        session.rollback()
        return _response({"error": "NIM sudah terdaftar."}, 409)
    return _response(record.to_dict(), 201)


@view_config(route_name="mahasiswa_update")
def update_mahasiswa(request):
    """Memperbarui semua field mahasiswa berdasarkan ID."""
    data, error = _parse_payload(request)
    if error:
        return _response({"error": error}, 400)
    if data is None:
        return _response({"error": "Payload tidak valid."}, 400)

    session = _session_for(request)
    record = session.get(Mahasiswa, int(request.matchdict["id"]))
    if record is None:
        return _response({"error": "Mahasiswa tidak ditemukan."}, 404)

    for field, value in data.items():
        setattr(record, field, value)
    try:
        session.commit()
    except IntegrityError:
        session.rollback()
        return _response({"error": "NIM sudah digunakan mahasiswa lain."}, 409)
    return _response(record.to_dict())


@view_config(route_name="mahasiswa_delete")
def delete_mahasiswa(request):
    """Menghapus data mahasiswa berdasarkan ID."""
    session = _session_for(request)
    record = session.get(Mahasiswa, int(request.matchdict["id"]))
    if record is None:
        return _response({"error": "Mahasiswa tidak ditemukan."}, 404)

    session.delete(record)
    session.commit()
    return _response({"message": "Mahasiswa berhasil dihapus."})
