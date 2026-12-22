# Wayback Bus: College Bus Management Portal

A **Django** web app for managing college bus transport: routes, buses, bus passes, and daily attendance, with separate portals for **admins**, **teachers** and **students**.

## Features

| Role | What they can do |
| --- | --- |
| **Admin** | Manage teachers, students, buses and routes; assign a teacher and students to each bus; view and download reports; bulk import and export data |
| **Teacher** | Dashboard for their assigned bus, mark and review attendance, attendance reports, profile |
| **Student** | Dashboard, digital bus pass (route, boarding point, validity, payment status), attendance history, profile |

Also included: a bus-location API (`/api/bus/<id>/location/`) for the map view, Excel import/export (openpyxl / pandas), and Bootstrap 5 forms (django-crispy-forms).

## Tech stack

Python, Django 5.1, SQLite (local), Gunicorn + WhiteNoise for production, Bootstrap 5, Leaflet maps. A `render.yaml` is included for one-click deploy on Render.

## Run locally

```bash
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env          # set SECRET_KEY, keep DEBUG=True for local dev
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver    # http://127.0.0.1:8000
```

## Configuration

| Variable | Purpose |
| --- | --- |
| `SECRET_KEY` | Django secret key. **Always set a long random value in production.** |
| `DEBUG` | `True` for local development only |

Never commit a real `.env` (it is git-ignored). Generate a key with:

```bash
python -c "from django.core.management.utils import get_random_secret_key as g; print(g())"
```

## Project layout

| Path | Purpose |
| --- | --- |
| `bus_management/` | Django project settings and URLs |
| `admin_portal/` | Models (Student, Teacher, Bus, BusPass, attendance, reports) and admin/teacher/student views |
| `authentication/` | Login handling |
| `templates/` | Bootstrap templates for each portal |
| `render.yaml`, `Procfile` | Deployment config |

## Related

[wayback](https://github.com/mrinnovator503/wayback): RFID attendance logger and live dashboard for the bus.

## License

MIT. See [LICENSE](LICENSE).
