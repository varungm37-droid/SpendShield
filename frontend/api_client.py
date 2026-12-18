from typing import Any, Dict, List, Tuple
import requests

from backend.service import SpendShieldBackend


class SpendShieldClient:
"""HTTP client for the SpendShield FastAPI backend with direct-service fallback."""

def __init__(
    self,
    base_url: str = "http://127.0.0.1:8000",
    timeout: float = 5.0,
    allow_fallback: bool = True,
) -> None:
    self.base_url = base_url.rstrip("/")
    self.timeout = timeout
    self.allow_fallback = allow_fallback
    self._local = SpendShieldBackend()
    self._local.initialize()

def is_backend_online(self) -> bool:
    try:
        resp = requests.get(f"{self.base_url}/health", timeout=self.timeout)
        return resp.status_code == 200 and bool(resp.json().get("database"))
    except requests.RequestException:
        return False

def login(self, username: str, password: str) -> Tuple[bool, Any]:
    try:
        resp = requests.post(
            f"{self.base_url}/auth/login",
            json={"username": username, "password": password},
            timeout=self.timeout,
        )
        if resp.status_code == 200:
            return True, resp.json()["user"]
        return False, resp.json().get("detail", "Login failed.")
    except requests.RequestException:
        if self.allow_fallback:
            return self._local.login(username, password)
        return False, "Backend API is unreachable."

def register(self, username: str, email: str, password: str) -> Tuple[bool, str]:
    try:
        resp = requests.post(
            f"{self.base_url}/auth/register",
            json={"username": username, "email": email, "password": password},
            timeout=self.timeout,
        )
        if resp.status_code == 200:
            return True, resp.json().get("message", "Account created.")
        return False, resp.json().get("detail", "Registration failed.")
    except requests.RequestException:
        if self.allow_fallback:
            return self._local.register(username, email, password)
        return False, "Backend API is unreachable."

def list_transactions(self, user_id: int) -> List[Dict[str, Any]]:
    try:
        resp = requests.get(f"{self.base_url}/transactions/{user_id}", timeout=self.timeout)
        resp.raise_for_status()
        return resp.json().get("transactions", [])
    except requests.RequestException:
        return self._local.list_transactions(user_id) if self.allow_fallback else []

def create_transaction(
    self,
    user_id: int,
    amount: float,
    tx_type: str,
    category: str,
    description: str,
    tx_date: str,
) -> Tuple[bool, str]:
    try:
        resp = requests.post(
            f"{self.base_url}/transactions",
            json={
                "user_id": user_id,
                "amount": amount,
                "type": tx_type,
                "category": category,
                "description": description,
                "date": tx_date,
            },
            timeout=self.timeout,
        )
        if resp.status_code == 200:
            return True, resp.json().get("message", "Transaction saved.")
        return False, resp.json().get("detail", "Failed to save transaction.")
    except requests.RequestException:
        if self.allow_fallback:
            return self._local.create_transaction(
                user_id, amount, tx_type, category, description, tx_date
            )
        return False, "Backend API is unreachable."

def import_transactions_csv(self, uploaded_file: Any, user_id: int) -> Tuple[int, List[str]]:
    try:
        uploaded_file.seek(0)
        files = {"file": (getattr(uploaded_file, "name", "import.csv"), uploaded_file, "text/csv")}
        resp = requests.post(
            f"{self.base_url}/transactions/import-csv",
            data={"user_id": str(user_id)},
            files=files,
            timeout=max(self.timeout, 15.0),
        )
        resp.raise_for_status()
        payload = resp.json()
        return int(payload.get("imported", 0)), list(payload.get("errors", []))
    except Exception:
        if self.allow_fallback:
            uploaded_file.seek(0)
            return self._local.import_transactions_csv(uploaded_file, user_id)
        return 0, ["Backend CSV import failed."]

def analytics_bundle(self, user_id: int) -> Dict[str, Any]:
    try:
        resp = requests.get(f"{self.base_url}/analytics/{user_id}", timeout=self.timeout)
        resp.raise_for_status()
        return resp.json()
    except requests.RequestException:
        return self._local.analytics_bundle(user_id) if self.allow_fallback else {}

def export_csv(self, user_id: int) -> bytes:
    try:
        resp = requests.get(f"{self.base_url}/reports/{user_id}/csv", timeout=self.timeout)
        resp.raise_for_status()
        return resp.content
    except requests.RequestException:
        return self._local.export_csv(user_id) if self.allow_fallback else b""

def export_pdf(self, user_id: int) -> bytes:
    try:
        resp = requests.get(f"{self.base_url}/reports/{user_id}/pdf", timeout=self.timeout)
        resp.raise_for_status()
        return resp.content
    except requests.RequestException:
        return self._local.export_pdf(user_id) if self.allow_fallback else b""

@property
def local_service(self) -> SpendShieldBackend:
    return self._local
