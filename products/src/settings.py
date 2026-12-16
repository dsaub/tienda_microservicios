import os


SERVICES = {
    "auth": os.getenv("AUTH_SERVICE_URL", None)
}

INTERNAL_TOKEN = os.getenv("INTERNAL_TOKEN", None)