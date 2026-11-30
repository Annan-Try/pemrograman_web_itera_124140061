"""View halaman informasi dan status API."""

from pyramid.response import Response
from pyramid.view import view_config


@view_config(route_name="home")
def home(request):
    """Menampilkan informasi endpoint API yang tersedia."""
    return Response(
        json_body={
            "message": "RESTful API Mahasiswa dan Matakuliah",
            "endpoints": ["/api/mahasiswa", "/api/matakuliah"],
        }
    )
