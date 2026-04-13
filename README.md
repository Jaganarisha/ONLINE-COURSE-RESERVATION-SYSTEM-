# 🎓 EduReserve — Online Course Reservation System

A professional, full-featured Course Reservation System built entirely in
**Python** using only the standard library (Tkinter + SQLite).

---

## ▶ HOW TO RUN

### Windows
```
Double-click  run.bat
```
OR open a terminal in this folder and type:
```
python main.py
```

### Mac / Linux
```
python3 main.py
```

### Requirements
- **Python 3.8+** with Tkinter included
  - Windows: Tkinter is bundled with the official Python installer from python.org ✅
  - Mac:     `brew install python-tk`
  - Ubuntu:  `sudo apt install python3-tk`
- **No pip installs needed** — uses only stdlib modules

---

## 🔐 Login Credentials

| Role    | Username | Password   |
|---------|----------|------------|
| Admin   | `admin`  | `admin123` |
| Student | Register via the app |

---

## ✨ Features

### Landing Page
- Animated gradient hero canvas
- Navigation bar with hover links
- Feature cards grid
- "Browse without login" guest mode

### Student Features
- Register / Login with validation
- Dashboard with stats & recent enrollments
- Course browser — search + filter by category
- One-click enrollment with seat check
- My Reservations — view & cancel
- Profile — edit info & change password

### Admin Features
- Admin Dashboard — 5 KPI tiles + charts
- Course Manager — Add / Edit / Delete / Toggle status (inline form)
- Students Directory — view, delete, inspect enrollments
- All Reservations — full system audit table

### Database (SQLite — auto-created on first run)
- `users`        — id, full_name, email, username, password (SHA-256), phone, role
- `courses`      — id, title, instructor, category, duration, price, capacity, enrolled, description, schedule, status
- `reservations` — id, user_id (FK), course_id (FK), status, reserved_at
- 8 sample courses pre-loaded automatically

---

## 📁 File Structure
```
EduReserve/
├── main.py          ← Single Python file — entire application
├── run.bat          ← Windows one-click launcher
├── README.md        ← This file
└── edureserve.db    ← Auto-created SQLite database (on first run)
```

---

## 🎨 Design
- **Color scheme:** Deep blue primary (#1565C0) + Cyan accent + White cards
- **Sidebar navigation** with active state & hover effects
- **Auto-dismiss Toast notifications** (success / error / warning / info)
- **Progress bars** in admin dashboard
- **Hover-animated buttons** (8 presets)
- **Category color-coded** course cards
- Minimum window: 1024 × 680
