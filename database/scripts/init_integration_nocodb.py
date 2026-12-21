"""Crée l'intégration PostgreSQL de NocoDB si elle n'existe pas encore.

À lancer une fois l'infrastructure démarrée (depuis le dossier `database/`) :

    uv run --env-file ../.env scripts/init_integration_nocodb.py

Le script s'authentifie avec le super admin bootstrappé via NC_ADMIN_EMAIL /
NC_ADMIN_PASSWORD (voir `.env`), puis crée l'intégration "AdabtExplore"
(pointant vers la base `adapt_explore` du service `db`) via l'API de NocoDB.
Idempotent : sans effet si l'intégration existe déjà.
"""

import json
import os
import sys
import time
import urllib.error
import urllib.request

NOCODB_URL = os.environ.get("NOCODB_URL", "http://localhost:8080").rstrip("/")
ADMIN_EMAIL = os.environ.get("NC_ADMIN_EMAIL", "admin@nocodb.com")
ADMIN_PASSWORD = os.environ.get("NC_ADMIN_PASSWORD", "")
INTEGRATION_TITLE = os.environ.get("NOCODB_INTEGRATION_TITLE", "AdabtExplore")

# La connexion est résolue depuis le conteneur NocoDB : le host est le nom du
# service compose `db`, pas localhost.
INTEGRATION = {
    "title": INTEGRATION_TITLE,
    "type": "database",
    "sub_type": "pg",
    "is_private": False,
    "config": {
        "client": "pg",
        "connection": {
            "host": os.environ.get("DB_HOST", "db"),
            "port": int(os.environ.get("DB_PORT", "5432")),
            "user": os.environ.get("POSTGRES_USER", "admin"),
            "password": os.environ.get("POSTGRES_PASSWORD", ""),
            "database": os.environ.get("NOCODB_INTEGRATION_DB", "adapt_explore"),
        },
        "searchPath": ["public"],
    },
}


def request(method, path, token=None, payload=None):
    url = f"{NOCODB_URL}{path}"
    data = json.dumps(payload).encode() if payload is not None else None
    req = urllib.request.Request(url, data=data, method=method)
    req.add_header("Content-Type", "application/json")
    if token:
        req.add_header("xc-auth", token)  # JWT de signin (xc-token = API token)
    try:
        with urllib.request.urlopen(req, timeout=30) as res:
            body = res.read().decode()
            return res.status, json.loads(body) if body else None
    except urllib.error.HTTPError as e:
        body = e.read().decode()
        try:
            return e.code, json.loads(body)
        except json.JSONDecodeError:
            return e.code, {"msg": body}


def wait_for_nocodb(max_seconds=300):
    deadline = time.time() + max_seconds
    while time.time() < deadline:
        try:
            status, _ = request("GET", "/api/v1/health")
            if status == 200:
                return
        except urllib.error.URLError:
            pass
        time.sleep(3)
    raise RuntimeError(f"NocoDB not reachable at {NOCODB_URL} after {max_seconds}s")


def signin():
    status, body = request(
        "POST",
        "/api/v1/auth/user/signin",
        payload={"email": ADMIN_EMAIL, "password": ADMIN_PASSWORD},
    )
    if status == 200 and isinstance(body, dict) and body.get("token"):
        return body["token"]
    raise RuntimeError(f"signin failed ({ADMIN_EMAIL}) -> HTTP {status}: {body}")


def get_default_workspace_id(token):
    status, body = request("GET", "/api/v2/meta/workspaces", token=token)
    if status != 200:
        raise RuntimeError(f"list workspaces -> HTTP {status}: {body}")
    workspaces = (body or {}).get("list") or []
    if not workspaces:
        raise RuntimeError("no workspace found (expected the default one)")
    return workspaces[0]["id"]


def list_integrations(token, workspace_id):
    status, body = request(
        "GET",
        f"/api/v2/meta/workspaces/{workspace_id}/integrations?type=database",
        token=token,
    )
    if status != 200:
        raise RuntimeError(f"list integrations -> HTTP {status}: {body}")
    return (body or {}).get("list") or []


def create_integration(token, workspace_id):
    status, body = request(
        "POST",
        f"/api/v2/meta/workspaces/{workspace_id}/integrations",
        token=token,
        payload=INTEGRATION,
    )
    if status not in (200, 201):
        raise RuntimeError(f"create integration -> HTTP {status}: {body}")


def main():
    print(f"[init-nocodb] waiting for NocoDB at {NOCODB_URL} ...")
    wait_for_nocodb()
    print("[init-nocodb] NocoDB is up, signing in ...")
    token = signin()
    workspace_id = get_default_workspace_id(token)

    existing = list_integrations(token, workspace_id)
    if any(i.get("title") == INTEGRATION_TITLE for i in existing):
        print(f'[init-nocodb] integration "{INTEGRATION_TITLE}" already exists, nothing to do')
        return

    print(f'[init-nocodb] creating integration "{INTEGRATION_TITLE}" ...')
    create_integration(token, workspace_id)
    print("[init-nocodb] done")


if __name__ == "__main__":
    try:
        main()
    except RuntimeError as e:
        print(f"[init-nocodb] ERROR: {e}", file=sys.stderr)
        sys.exit(1)
