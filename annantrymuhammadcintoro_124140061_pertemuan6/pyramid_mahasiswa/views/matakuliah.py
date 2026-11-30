"""Controller CRUD JSON untuk resource matakuliah."""

from pyramid.response import Response
from pyramid.view import view_config
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from pyramid_mahasiswa.models import Matakuliah

_REQUIRED_FIELDS = ("kode_mk", "nama_mk", "sks", "semester")


def _response(data, status=200):
    """Membuat respons JSON dengan status HTTP yang diberikan."""
    return Response(json_body=data, status=status)


def _session_for(request):
    """Membuka sesi database dan menjadwalkan penutupannya setelah request."""
    session = request.registry.db_session_factory()
    request.add_finished_callback(lambda _request: session.close())
    return session


def _parse_payload(request):
    """Membaca dan memvalidasi JSON, mengembalikan (data, error)."""
    try:
        payload = request.json_body
    except (ValueError, UnicodeDecodeError):
        return None, "Body harus berupa JSON yang valid."

    if not isinstance(payload, dict):
        return None, "Body JSON harus berupa object."

    missing = [field for field in _REQUIRED_FIELDS if field not in payload]
    if missing:
        return None, f"Field wajib belum diisi: {', '.join(missing)}."

    for field in ("kode_mk", "nama_mk"):
        if not isinstance(payload[field], str) or not payload[field].strip():
            return None, f"Field {field} harus berupa teks dan tidak boleh kosong."

    for field in ("sks", "semester"):
        value = payload[field]
        if isinstance(value, bool) or not isinstance(value, int):
            return None, f"Field {field} harus berupa bilangan bulat."
        if value <= 0:
            return None, f"Field {field} harus lebih besar dari nol."

    return {
        "kode_mk": payload["kode_mk"].strip(),
        "nama_mk": payload["nama_mk"].strip(),
        "sks": payload["sks"],
        "semester": payload["semester"],
    }, None


@view_config(route_name="matakuliah_list")
def list_matakuliah(request):
    """Mengembalikan seluruh data matakuliah."""
    session = _session_for(request)
    records = session.scalars(
        select(Matakuliah).order_by(Matakuliah.id)
    ).all()
    return _response([record.to_dict() for record in records])


@view_config(route_name="matakuliah_detail")
def get_matakuliah(request):
    """Mengembalikan detail matakuliah berdasarkan ID atau 404."""
    session = _session_for(request)
    record = session.get(Matakuliah, int(request.matchdict["id"]))
    if record is None:
        return _response({"error": "Matakuliah tidak ditemukan."}, 404)
    return _response(record.to_dict())


@view_config(route_name="matakuliah_create")
def create_matakuliah(request):
    """Memvalidasi dan menyimpan data matakuliah baru."""
    data, error = _parse_payload(request)
    if error:
        return _response({"error": error}, 400)
    if data is None:
        return _response({"error": "Payload tidak valid."}, 400)

    session = _session_for(request)
    record = Matakuliah(**data)
    session.add(record)
    try:
        session.commit()
    except IntegrityError:
        session.rollback()
        return _response({"error": "kode_mk sudah terdaftar."}, 409)
    return _response(record.to_dict(), 201)


@view_config(route_name="matakuliah_update")
def update_matakuliah(request):
    """Memperbarui semua field matakuliah berdasarkan ID."""
    data, error = _parse_payload(request)
    if error:
        return _response({"error": error}, 400)
    if data is None:
        return _response({"error": "Payload tidak valid."}, 400)

    session = _session_for(request)
    record = session.get(Matakuliah, int(request.matchdict["id"]))
    if record is None:
        return _response({"error": "Matakuliah tidak ditemukan."}, 404)

    for field, value in data.items():
        setattr(record, field, value)
    try:
        session.commit()
    except IntegrityError:
        session.rollback()
        return _response({"error": "kode_mk sudah digunakan matakuliah lain."}, 409)
    return _response(record.to_dict())


@view_config(route_name="matakuliah_delete")
def delete_matakuliah(request):
    """Menghapus matakuliah berdasarkan ID."""
    session = _session_for(request)
    record = session.get(Matakuliah, int(request.matchdict["id"]))
    if record is None:
        return _response({"error": "Matakuliah tidak ditemukan."}, 404)

    session.delete(record)
    session.commit()
    return _response({"message": "Matakuliah berhasil dihapus."})
