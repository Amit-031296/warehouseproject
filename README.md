# This Project is named as Warehouse management system which includes 

# 5×5 Warehouse Shuttle Dashboard

This is the API documentation for Full-stack warehouse management application featuring a **5×5 shuttle floor grid** (`A1`–`E5`), **A1 transfer point** operations (`Load` and `Unload`), **role-based access control (RBAC)** (`admin`, `technician`, `auditor`), and an **Admin User Management Modal**.

## Features

- **5×5 Warehouse Floor (`A1`–`E5`)**:
  - `A1` designated as the **Transfer Point (In / Out)**.
  - **Green** slots indicate unoccupied/available storage; **Red** slots indicate occupied storage with pallet ID, SKU, units, and description.
  - Clicking an unoccupied slot pre-selects it for loading; clicking an occupied slot pre-selects it for unloading.
- **Load & Unload Operations**:
  - **Load (`A1 → Storage`)**: Submit pallet ID, SKU, units, optional description, and either pick an empty slot or auto-assign the nearest available slot.
  - **Unload (`Storage → A1`)**: Select an occupied slot or enter a Pallet ID to preview pallet details and unload back to `A1`.
- **Authentication & Roles**:
  - Username & password login (`POST /api/login/`) with Basic authentication (username and password).
  - **Auditor**: Read-only access to the 5×5 warehouse grid and slot details.
  - **Technician**: View grid + load and unload pallets.
  - **Admin**: Full access including resetting seed data and managing users/roles (`Add`, `Update`, `Delete`).

---

## Project Structure

```text
ClientProjectSystem
  ├── ClientProjectSystem  # Django REST Framework project
  │     ├── asgi.py
  │     ├── settings.py
  │     ├── urls.py
  │     ├── wsgi.py
  ├── db.sqlite3
  ├── manage.py
  ├── ClientProject  # app1 
  │     ├── admin.py
  │     ├── apps.py
  │     ├── models.py
  │     ├── serializers.py
  │     ├── tests.py
  │     ├── urls.py
  │     ├── views.py  # Login & Logout views
  ├── warehouse  # app2
  │     ├── admin.py
  │     ├── apps.py
  │     ├── models.py
  │     ├── permissions.py # Role permission classes (Admin, Technician, Auditor)
  │     ├── serializers.py
  │     ├── services.py
  │     ├── tests.py
  │     ├── urls.py
  │     ├── user_serializers.py
  │     ├── user_views.py  # Admin user CRUD ViewSet (/api/users/)
  │     ├── views.py   # Warehouse floor, load, unload, reset endpoints

```

---

## Local Setup

### 1. Backend (Django REST Framework)

```bash
cd ClientProjectSystem
python -m venv env
source env/bin/activate  # On Windows: .venv\Scripts\activate
pip install -r requirements.txt

python manage.py makemigrations
python manage.py migrate
python manage.py runserver
```

## API Endpoints

| Method | Endpoint | Access | Description |
| :--- | :--- | :--- | :--- |
| `POST` | `/api//login` | Public | Authenticate with `username` and `password`; return `user` (`id`, `username`, `role`) |
| `POST` | `/api/logout/` | Authenticated | Logout `user` |
| `GET` | `/api/warehouse/` | Auditor, Technician, Admin | Fetch 5×5 slots and occupancy counts |
| `POST` | `/api/warehouse/load/` | Technician, Admin | Load pallet from `A1` into a target or nearest empty slot |
| `POST` | `/api/warehouse/unload/` | Technician, Admin | Unload pallet from slot or pallet ID back to `A1` |
| `POST` | `/api/warehouse/reset/` | Admin | Reset warehouse slots to synthetic seed state |
| `GET / POST / PATCH / DELETE` | `/api/users/` | Admin | List, create, update, and delete users and assign roles |

---

## Deployment Notes

- **Backend**: Set `DEBUG=False`, configure a strong `SECRET_KEY`, set `ALLOWED_HOSTS` and `CORS_ALLOWED_ORIGINS` and serve with Gunicorn behind HTTPS.

