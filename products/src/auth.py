import requests
from . import settings
def get_user(token: str) -> dict | None:
    response = requests.get(f"{settings.SERVICES['auth']}/user", headers={"Authorization": f"Bearer {token}", "X-Internal-Token": settings.INTERNAL_TOKEN})
    if (response.status_code != 200):
        return None
    return response.json()