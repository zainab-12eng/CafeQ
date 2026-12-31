# CafeQ: Cafeteria Management System

## Run (install and start MongoDB Community Server first)
    pip install -r requirements.txt
    python app.py          # open http://localhost:5000
    python -m pytest       # unit tests

Phones on the same Wi-Fi: open http://<your-PC-IP>:5000 (find the IP with `ipconfig`).

## First logins (change these passwords on the Users page before sharing the site)
- Admin: admin@cafeq.local / admin123
- Cashier: staff@cafeq.local / staff123

## Put it online (PythonAnywhere)
1. Upload the zip and run `unzip CafeQ.zip` in a Bash console.
2. Web tab: add a new web app, choose Flask, and set the path to `cafeq/app.py`.
3. In the WSGI file check that it says `from app import app as application`, then Reload.

## Structure
templates/ (web pages), app.py (Flask logic), services.py (business rules), db.py (MongoDB)
