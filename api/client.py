"""
Nama: Fairuza Luthfiana
NIM: F1D02310111
"""

import requests
from typing import Optional
from models.post import Post

BASE_URL = "https://api.pahrul.my.id/api"
TIMEOUT = 10 


class ApiError(Exception):
    def __init__(self, message: str, status_code: Optional[int] = None, detail: Optional[str] = None):
        super().__init__(message)
        self.status_code = status_code
        self.detail = detail

    def __str__(self):
        base = super().__str__()
        if self.status_code:
            base = f"[{self.status_code}] {base}"
        if self.detail:
            base = f"{base}\nDetail: {self.detail}"
        return base


class PostApiClient:

    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            "Content-Type": "application/json",
            "Accept": "application/json",
        })

    def _handle_response(self, response: requests.Response) -> dict:
        try:
            data = response.json()
        except Exception:
            data = {}

        if response.status_code in (200, 201, 202, 204):
            return data

        if response.status_code == 422:
            errors = data.get("errors", {})
            messages = []
            for field_name, msgs in errors.items():
                if isinstance(msgs, list):
                    messages.append(f"{field_name}: {', '.join(msgs)}")
                else:
                    messages.append(f"{field_name}: {msgs}")
            detail = "\n".join(messages) if messages else data.get("message", "Validation error")
            raise ApiError("Validasi gagal", status_code=422, detail=detail)

        if response.status_code == 404:
            raise ApiError("Data tidak ditemukan", status_code=404)

        if not response.ok:
            msg = data.get("message", f"Server error: {response.status_code}")
            raise ApiError(msg, status_code=response.status_code)

        return data

    def get_all_posts(self) -> list[Post]:
        try:
            resp = self.session.get(f"{BASE_URL}/posts", timeout=TIMEOUT)
            data = self._handle_response(resp)
            posts_data = data if isinstance(data, list) else data.get("data", [])
            return [Post.from_dict(p) for p in posts_data]
        except ApiError:
            raise
        except requests.Timeout:
            raise ApiError("Request timeout — server tidak merespons dalam waktu yang ditentukan")
        except requests.ConnectionError:
            raise ApiError("Koneksi gagal — periksa koneksi internet Anda")
        except Exception as e:
            raise ApiError(f"Terjadi kesalahan tidak terduga: {str(e)}")

    def get_post(self, post_id: int) -> Post:
        try:
            resp = self.session.get(f"{BASE_URL}/posts/{post_id}", timeout=TIMEOUT)
            data = self._handle_response(resp)
            post_data = data.get("data", data)
            return Post.from_dict(post_data)
        except ApiError:
            raise
        except requests.Timeout:
            raise ApiError("Request timeout — server tidak merespons")
        except requests.ConnectionError:
            raise ApiError("Koneksi gagal — periksa koneksi internet Anda")
        except Exception as e:
            raise ApiError(f"Terjadi kesalahan tidak terduga: {str(e)}")

    def create_post(self, post_data: dict) -> Post:
        try:
            resp = self.session.post(f"{BASE_URL}/posts", json=post_data, timeout=TIMEOUT)
            data = self._handle_response(resp)
            # Coba berbagai kemungkinan struktur response
            if isinstance(data, dict):
                created = data.get("data") or data.get("post") or data
            else:
                created = post_data  # fallback: gunakan data yang dikirim
            # Pastikan minimal ada field yang dibutuhkan
            if not isinstance(created, dict):
                created = post_data
            if "id" not in created:
                created = {**post_data, "id": created.get("id", 0)}
            return Post.from_dict(created)
        except ApiError:
            raise
        except requests.Timeout:
            raise ApiError("Request timeout — server tidak merespons")
        except requests.ConnectionError:
            raise ApiError("Koneksi gagal — periksa koneksi internet Anda")
        except Exception as e:
            raise ApiError(f"Terjadi kesalahan tidak terduga: {str(e)}")

    def update_post(self, post_id: int, post_data: dict) -> Post:
        try:
            resp = self.session.put(f"{BASE_URL}/posts/{post_id}", json=post_data, timeout=TIMEOUT)
            data = self._handle_response(resp)
            updated = data.get("data", data)
            return Post.from_dict(updated)
        except ApiError:
            raise
        except requests.Timeout:
            raise ApiError("Request timeout — server tidak merespons")
        except requests.ConnectionError:
            raise ApiError("Koneksi gagal — periksa koneksi internet Anda")
        except Exception as e:
            raise ApiError(f"Terjadi kesalahan tidak terduga: {str(e)}")

    def delete_post(self, post_id: int) -> bool:
        try:
            resp = self.session.delete(f"{BASE_URL}/posts/{post_id}", timeout=TIMEOUT)
            if resp.status_code == 204 or resp.status_code == 200:
                return True
            self._handle_response(resp)
            return True
        except ApiError:
            raise
        except requests.Timeout:
            raise ApiError("Request timeout — server tidak merespons")
        except requests.ConnectionError:
            raise ApiError("Koneksi gagal — periksa koneksi internet Anda")
        except Exception as e:
            raise ApiError(f"Terjadi kesalahan tidak terduga: {str(e)}")
