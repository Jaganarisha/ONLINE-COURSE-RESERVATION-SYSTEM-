"""
╔══════════════════════════════════════════════════════════════╗
║        ONLINE COURSE RESERVATION SYSTEM                      ║
║        Built with Python + Tkinter + SQLite                  ║
║                                                              ║
║  Run:   python main.py                                       ║
║  Admin: username=admin  password=admin123                    ║
╚══════════════════════════════════════════════════════════════╝
"""

import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
import hashlib
import os
import sys
import webbrowser
from datetime import datetime

# ══════════════════════════════════════════════════════════════
#  THEME  ── Colors · Fonts · Sizes
# ══════════════════════════════════════════════════════════════

C = type("C", (), {
    # Blues
    "PRIMARY":        "#1565C0",
    "PRIMARY_D":      "#0D47A1",
    "PRIMARY_L":      "#1976D2",
    "PRIMARY_HOV":    "#1248A0",
    # Accent
    "ACCENT":         "#00ACC1",
    "ACCENT_L":       "#26C6DA",
    # Semantic
    "SUCCESS":        "#2E7D32",
    "SUCCESS_L":      "#43A047",
    "DANGER":         "#C62828",
    "DANGER_L":       "#E53935",
    "WARNING":        "#E65100",
    "WARNING_L":      "#F57C00",
    "INFO":           "#0277BD",
    # Background
    "BG":             "#F0F4F8",
    "BG_CARD":        "#FFFFFF",
    "BG_SIDE":        "#0D47A1",
    "BG_SIDE_H":      "#1565C0",
    "BG_DARK":        "#0A2342",
    "BG_HDR":         "#1565C0",
    # Text
    "FG":             "#1A1A2E",
    "FG_MED":         "#455A64",
    "FG_LIGHT":       "#78909C",
    "FG_WHITE":       "#FFFFFF",
    "FG_SIDE":        "#B3C5E8",
    # Border
    "BORDER":         "#CFD8DC",
    "DIVIDER":        "#E8EDF2",
    # Table
    "TBL_HDR_BG":     "#1565C0",
    "TBL_HDR_FG":     "#FFFFFF",
    "TBL_EVEN":       "#EEF2F7",
    "TBL_ODD":        "#FFFFFF",
    "TBL_SEL":        "#BBDEFB",
})()

F = type("F", (), {
    "H1":   ("Segoe UI", 26, "bold"),
    "H2":   ("Segoe UI", 20, "bold"),
    "H3":   ("Segoe UI", 15, "bold"),
    "H4":   ("Segoe UI", 12, "bold"),
    "BODY": ("Segoe UI", 11),
    "BOLD": ("Segoe UI", 11, "bold"),
    "SM":   ("Segoe UI", 10),
    "SMB":  ("Segoe UI", 10, "bold"),
    "XS":   ("Segoe UI", 9),
    "BTN":  ("Segoe UI", 11, "bold"),
    "BTSM": ("Segoe UI", 10, "bold"),
    "NAV":  ("Segoe UI", 11, "bold"),
    "LOGO": ("Segoe UI", 17, "bold"),
    "STAT": ("Segoe UI", 28, "bold"),
    "LAND": ("Segoe UI", 32, "bold"),
    "LSUB": ("Segoe UI", 14),
    "TH":   ("Segoe UI", 10, "bold"),
    "TR":   ("Segoe UI", 10),
})()


# ══════════════════════════════════════════════════════════════
#  DATABASE MANAGER
# ══════════════════════════════════════════════════════════════

class DB:
    """All database operations."""

    def __init__(self, path="edureserve.db"):
        self.path = path
        self._init()

    def _conn(self):
        c = sqlite3.connect(self.path)
        c.row_factory = sqlite3.Row
        c.execute("PRAGMA foreign_keys=ON")
        return c

    def _init(self):
        with self._conn() as c:
            c.executescript("""
                CREATE TABLE IF NOT EXISTS users (
                    id         INTEGER PRIMARY KEY AUTOINCREMENT,
                    full_name  TEXT NOT NULL,
                    email      TEXT UNIQUE NOT NULL,
                    username   TEXT UNIQUE NOT NULL,
                    password   TEXT NOT NULL,
                    phone      TEXT DEFAULT '',
                    role       TEXT NOT NULL DEFAULT 'student',
                    created_at TEXT DEFAULT (datetime('now'))
                );
                CREATE TABLE IF NOT EXISTS courses (
                    id          INTEGER PRIMARY KEY AUTOINCREMENT,
                    title       TEXT NOT NULL,
                    instructor  TEXT NOT NULL,
                    category    TEXT NOT NULL,
                    duration    TEXT NOT NULL,
                    price       REAL NOT NULL DEFAULT 0,
                    capacity    INTEGER NOT NULL DEFAULT 30,
                    enrolled    INTEGER NOT NULL DEFAULT 0,
                    description TEXT DEFAULT '',
                    schedule    TEXT DEFAULT '',
                    status      TEXT NOT NULL DEFAULT 'active',
                    created_at  TEXT DEFAULT (datetime('now'))
                );
                CREATE TABLE IF NOT EXISTS reservations (
                    id          INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id     INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
                    course_id   INTEGER NOT NULL REFERENCES courses(id) ON DELETE CASCADE,
                    status      TEXT NOT NULL DEFAULT 'confirmed',
                    reserved_at TEXT DEFAULT (datetime('now')),
                    UNIQUE(user_id, course_id)
                );
                CREATE TABLE IF NOT EXISTS videos (
                    id          INTEGER PRIMARY KEY AUTOINCREMENT,
                    course_id   INTEGER REFERENCES courses(id) ON DELETE CASCADE,
                    title       TEXT NOT NULL,
                    description TEXT DEFAULT '',
                    youtube_url TEXT NOT NULL,
                    duration    TEXT DEFAULT '',
                    category    TEXT DEFAULT '',
                    level       TEXT DEFAULT 'Beginner',
                    created_at  TEXT DEFAULT (datetime('now'))
                );
            """)
            # Seed admin
            if not c.execute("SELECT 1 FROM users WHERE role='admin'").fetchone():
                c.execute("INSERT INTO users(full_name,email,username,password,role) VALUES(?,?,?,?,?)",
                          ("System Admin","admin@edureserve.com","admin",self._hash("admin123"),"admin"))
            # Seed courses
            if not c.execute("SELECT 1 FROM courses").fetchone():
                courses = [
                    ("Python for Beginners","Dr. Sarah Johnson","Programming","8 Weeks",99.99,50,
                     "Master Python from scratch with real projects.","Mon/Wed 6:00-8:00 PM"),
                    ("Web Development Bootcamp","Prof. Michael Chen","Web Dev","12 Weeks",149.99,40,
                     "Full-stack: HTML, CSS, JS, React, Node.js.","Tue/Thu 7:00-9:00 PM"),
                    ("Data Science & ML","Dr. Aisha Patel","Data Science","10 Weeks",179.99,35,
                     "Python, pandas, scikit-learn, visualization.","Sat 10:00 AM-2:00 PM"),
                    ("UI/UX Design","Emma Rodriguez","Design","6 Weeks",79.99,45,
                     "Wireframing, prototyping, Figma, Adobe XD.","Wed/Fri 5:00-7:00 PM"),
                    ("Cloud Computing AWS","James Wilson","Cloud","8 Weeks",199.99,30,
                     "AWS core services, serverless, DevOps.","Tue/Thu 6:30-8:30 PM"),
                    ("Cybersecurity Essentials","Dr. Raj Kumar","Security","10 Weeks",159.99,25,
                     "Ethical hacking, penetration testing.","Mon/Thu 7:00-9:00 PM"),
                    ("Mobile App Dev","Lisa Park","Mobile","10 Weeks",169.99,35,
                     "Flutter & React Native from scratch.","Sat/Sun 9:00 AM-12:00 PM"),
                    ("Digital Marketing","Tom Anderson","Marketing","6 Weeks",89.99,60,
                     "SEO, social media, Google Ads, analytics.","Fri 6:00-9:00 PM"),
                ]
                c.executemany(
                    "INSERT INTO courses(title,instructor,category,duration,price,capacity,description,schedule) VALUES(?,?,?,?,?,?,?,?)",
                    courses)
            # Seed sample videos
            if not c.execute("SELECT 1 FROM videos").fetchone():
                videos = [
                    # Python
                    (None,"Python Full Course for Beginners","Complete Python tutorial covering variables, loops, functions and OOP.","https://www.youtube.com/watch?v=_uQrJ0TkZlc","4h 26min","Programming","Beginner"),
                    (None,"Python Object Oriented Programming","Learn OOP concepts: classes, inheritance, polymorphism in Python.","https://www.youtube.com/watch?v=Ej_02ICOIgs","2h 10min","Programming","Intermediate"),
                    (None,"Python for Data Science","Data analysis with Python, NumPy and pandas for beginners.","https://www.youtube.com/watch?v=LHBE6Q9XlzI","12h","Data Science","Beginner"),
                    # Web Dev
                    (None,"HTML & CSS Full Course","Build websites from scratch — HTML5, CSS3, Flexbox, Grid.","https://www.youtube.com/watch?v=G3e-cpL7ofc","6h 40min","Web Dev","Beginner"),
                    (None,"JavaScript Full Course","Modern JavaScript ES6+, DOM manipulation, async/await.","https://www.youtube.com/watch?v=PkZNo7MFNFg","3h 26min","Web Dev","Beginner"),
                    (None,"React JS Crash Course","Build React apps with hooks, components, and state management.","https://www.youtube.com/watch?v=w7ejDZ8SWv8","1h 48min","Web Dev","Intermediate"),
                    # Data Science
                    (None,"Machine Learning with Python","Intro to ML: regression, classification, clustering with scikit-learn.","https://www.youtube.com/watch?v=7eh4d6sabA0","2h 47min","Data Science","Intermediate"),
                    (None,"Data Analysis with Pandas","Master pandas for data cleaning, manipulation and analysis.","https://www.youtube.com/watch?v=vmEHCJofslg","1h 50min","Data Science","Beginner"),
                    # Design
                    (None,"UI/UX Design Fundamentals","Design principles, wireframing, colour theory and typography.","https://www.youtube.com/watch?v=c9Wg6Cb_YlU","1h 37min","Design","Beginner"),
                    (None,"Figma Tutorial for Beginners","Learn Figma: frames, components, prototyping and auto-layout.","https://www.youtube.com/watch?v=FTFaQWZBqQ8","2h 5min","Design","Beginner"),
                    # Cloud
                    (None,"AWS Cloud Practitioner","AWS fundamentals: EC2, S3, RDS, Lambda, IAM and more.","https://www.youtube.com/watch?v=SOTamWNgDKc","13h 33min","Cloud","Beginner"),
                    (None,"Docker for Beginners","Containerization with Docker — images, containers, compose.","https://www.youtube.com/watch?v=fqMOX6JJhGo","2h 10min","Cloud","Beginner"),
                    # Security
                    (None,"Ethical Hacking Full Course","Complete ethical hacking: recon, exploitation, post-exploitation.","https://www.youtube.com/watch?v=3Kq1MIfTWCE","15h","Security","Intermediate"),
                    (None,"Cybersecurity for Beginners","Network security basics, threats, firewalls and best practices.","https://www.youtube.com/watch?v=U_P23SqJaDc","3h 18min","Security","Beginner"),
                    # Mobile
                    (None,"Flutter Full Course","Build cross-platform mobile apps with Flutter and Dart.","https://www.youtube.com/watch?v=VPvVD8t02U8","12h 37min","Mobile","Beginner"),
                    (None,"React Native Tutorial","Build iOS & Android apps with React Native from scratch.","https://www.youtube.com/watch?v=0-S5a0eXPoc","5h 17min","Mobile","Beginner"),
                    # Marketing
                    (None,"Digital Marketing Full Course","SEO, social media, Google Ads, email marketing all-in-one.","https://www.youtube.com/watch?v=bixR-KIJKYM","7h 3min","Marketing","Beginner"),
                    (None,"SEO Tutorial for Beginners","Learn search engine optimisation techniques that actually work.","https://www.youtube.com/watch?v=xsVTqzratPs","1h 26min","Marketing","Beginner"),
                ]
                c.executemany(
                    "INSERT INTO videos(course_id,title,description,youtube_url,duration,category,level) VALUES(?,?,?,?,?,?,?)",
                    videos)

    @staticmethod
    def _hash(p): return hashlib.sha256(p.encode()).hexdigest()

    # ── Users ──────────────────────────────────────────────────
    def register(self, full_name, email, username, password, phone=""):
        try:
            with self._conn() as c:
                c.execute("INSERT INTO users(full_name,email,username,password,phone) VALUES(?,?,?,?,?)",
                          (full_name, email, username, self._hash(password), phone))
            return True, "Registration successful!"
        except sqlite3.IntegrityError as e:
            msg = "Email already registered." if "email" in str(e) else "Username already taken."
            return False, msg

    def login(self, username, password):
        with self._conn() as c:
            row = c.execute("SELECT * FROM users WHERE username=? AND password=?",
                            (username, self._hash(password))).fetchone()
        return dict(row) if row else None

    def get_users(self):
        with self._conn() as c:
            rows = c.execute(
                "SELECT id,full_name,email,username,phone,role,created_at FROM users WHERE role='student' ORDER BY created_at DESC"
            ).fetchall()
        return [dict(r) for r in rows]

    def update_user(self, uid, full_name, email, phone):
        try:
            with self._conn() as c:
                c.execute("UPDATE users SET full_name=?,email=?,phone=? WHERE id=?",
                          (full_name, email, phone, uid))
            return True, "Profile updated."
        except sqlite3.IntegrityError:
            return False, "Email already in use."

    def change_password(self, uid, old_pw, new_pw):
        with self._conn() as c:
            row = c.execute("SELECT 1 FROM users WHERE id=? AND password=?",
                            (uid, self._hash(old_pw))).fetchone()
            if not row:
                return False, "Current password is incorrect."
            c.execute("UPDATE users SET password=? WHERE id=?", (self._hash(new_pw), uid))
        return True, "Password changed successfully."

    def delete_user(self, uid):
        with self._conn() as c:
            c.execute("DELETE FROM users WHERE id=?", (uid,))
        return True, "User deleted."

    # ── Courses ────────────────────────────────────────────────
    def get_courses(self, status=None):
        q = "SELECT * FROM courses" + (" WHERE status=?" if status else "") + " ORDER BY created_at DESC"
        with self._conn() as c:
            rows = c.execute(q, (status,) if status else ()).fetchall()
        return [dict(r) for r in rows]

    def get_course(self, cid):
        with self._conn() as c:
            row = c.execute("SELECT * FROM courses WHERE id=?", (cid,)).fetchone()
        return dict(row) if row else None

    def add_course(self, title, instructor, category, duration, price, capacity, description="", schedule=""):
        try:
            with self._conn() as c:
                c.execute("INSERT INTO courses(title,instructor,category,duration,price,capacity,description,schedule) VALUES(?,?,?,?,?,?,?,?)",
                          (title, instructor, category, duration, price, capacity, description, schedule))
            return True, "Course added successfully!"
        except Exception as e:
            return False, str(e)

    def update_course(self, cid, **kw):
        allowed = {"title","instructor","category","duration","price","capacity","description","schedule","status"}
        upd = {k: v for k, v in kw.items() if k in allowed}
        if not upd: return False, "Nothing to update."
        sql = "UPDATE courses SET " + ", ".join(f"{k}=?" for k in upd) + " WHERE id=?"
        with self._conn() as c:
            c.execute(sql, list(upd.values()) + [cid])
        return True, "Course updated."

    def delete_course(self, cid):
        with self._conn() as c:
            c.execute("DELETE FROM courses WHERE id=?", (cid,))
        return True, "Course deleted."

    # ── Reservations ───────────────────────────────────────────
    def enroll(self, uid, cid):
        with self._conn() as c:
            course = c.execute("SELECT * FROM courses WHERE id=?", (cid,)).fetchone()
            if not course:
                return False, "Course not found."
            if course["status"] != "active":
                return False, "Course is not active."
            if course["enrolled"] >= course["capacity"]:
                return False, "Course is full."
            try:
                c.execute("INSERT INTO reservations(user_id,course_id) VALUES(?,?)", (uid, cid))
                c.execute("UPDATE courses SET enrolled=enrolled+1 WHERE id=?", (cid,))
                return True, "Enrolled successfully!"
            except sqlite3.IntegrityError:
                return False, "Already enrolled in this course."

    def cancel(self, uid, cid):
        with self._conn() as c:
            r = c.execute("DELETE FROM reservations WHERE user_id=? AND course_id=?", (uid, cid))
            if r.rowcount:
                c.execute("UPDATE courses SET enrolled=MAX(0,enrolled-1) WHERE id=?", (cid,))
                return True, "Reservation cancelled."
        return False, "Reservation not found."

    def is_enrolled(self, uid, cid):
        with self._conn() as c:
            return bool(c.execute("SELECT 1 FROM reservations WHERE user_id=? AND course_id=?", (uid, cid)).fetchone())

    def my_reservations(self, uid):
        with self._conn() as c:
            rows = c.execute("""
                SELECT r.id AS rid, r.reserved_at, r.status AS rstatus,
                       c.id AS cid, c.title, c.instructor, c.category,
                       c.duration, c.price, c.schedule, c.status AS cstatus
                FROM reservations r JOIN courses c ON r.course_id=c.id
                WHERE r.user_id=? ORDER BY r.reserved_at DESC
            """, (uid,)).fetchall()
        return [dict(r) for r in rows]

    def all_reservations(self):
        with self._conn() as c:
            rows = c.execute("""
                SELECT r.id, r.reserved_at, r.status,
                       u.full_name, u.email, u.username,
                       c.title, c.instructor, c.category
                FROM reservations r
                JOIN users u ON r.user_id=u.id
                JOIN courses c ON r.course_id=c.id
                ORDER BY r.reserved_at DESC
            """).fetchall()
        return [dict(r) for r in rows]

    # ── Videos ─────────────────────────────────────────────────
    def get_videos(self, category=None):
        if category and category != "All":
            q = "SELECT * FROM videos WHERE category=? ORDER BY id"
            with self._conn() as c:
                rows = c.execute(q, (category,)).fetchall()
        else:
            with self._conn() as c:
                rows = c.execute("SELECT * FROM videos ORDER BY id").fetchall()
        return [dict(r) for r in rows]

    def add_video(self, title, description, youtube_url, duration, category, level):
        try:
            with self._conn() as c:
                c.execute("INSERT INTO videos(title,description,youtube_url,duration,category,level) VALUES(?,?,?,?,?,?)",
                          (title, description, youtube_url, duration, category, level))
            return True, "Video added successfully!"
        except Exception as e:
            return False, str(e)

    def update_video(self, vid, **kw):
        allowed = {"title","description","youtube_url","duration","category","level"}
        upd = {k: v for k, v in kw.items() if k in allowed}
        if not upd: return False, "Nothing to update."
        sql = "UPDATE videos SET " + ", ".join(f"{k}=?" for k in upd) + " WHERE id=?"
        with self._conn() as c:
            c.execute(sql, list(upd.values()) + [vid])
        return True, "Video updated."

    def delete_video(self, vid):
        with self._conn() as c:
            c.execute("DELETE FROM videos WHERE id=?", (vid,))
        return True, "Video deleted."

    def stats(self):
        with self._conn() as c:
            stu  = c.execute("SELECT COUNT(*) FROM users WHERE role='student'").fetchone()[0]
            tc   = c.execute("SELECT COUNT(*) FROM courses").fetchone()[0]
            ac   = c.execute("SELECT COUNT(*) FROM courses WHERE status='active'").fetchone()[0]
            tr   = c.execute("SELECT COUNT(*) FROM reservations").fetchone()[0]
            nw   = c.execute("SELECT COUNT(*) FROM reservations WHERE reserved_at>=date('now','-7 days')").fetchone()[0]
            rev  = c.execute("SELECT COALESCE(SUM(c.price),0) FROM reservations r JOIN courses c ON r.course_id=c.id").fetchone()[0]
            pop  = c.execute("SELECT title,enrolled,capacity FROM courses ORDER BY enrolled DESC LIMIT 5").fetchall()
            cat  = c.execute("SELECT category, COUNT(r.id) cnt FROM courses c LEFT JOIN reservations r ON c.id=r.course_id GROUP BY category ORDER BY cnt DESC").fetchall()
        return {"students":stu,"courses":tc,"active":ac,"reservations":tr,"new_week":nw,"revenue":rev,
                "popular":[dict(r) for r in pop],"categories":[dict(r) for r in cat]}


# ══════════════════════════════════════════════════════════════
#  REUSABLE WIDGETS
# ══════════════════════════════════════════════════════════════

class Btn(tk.Frame):
    """Styled hover-animated button."""
    PRESETS = {
        "primary": (C.PRIMARY,   C.FG_WHITE, C.PRIMARY_HOV),
        "success": (C.SUCCESS,   C.FG_WHITE, C.SUCCESS_L),
        "danger":  (C.DANGER,    C.FG_WHITE, C.DANGER_L),
        "warning": (C.WARNING,   C.FG_WHITE, C.WARNING_L),
        "accent":  (C.ACCENT,    C.FG_WHITE, C.ACCENT_L),
        "ghost":   (C.BG,        C.FG_MED,   C.DIVIDER),
        "outline": (C.BG_CARD,   C.PRIMARY,  "#DDEEFF"),
        "dark":    (C.BG_DARK,   C.FG_WHITE, "#1A3A60"),
        "side":    (C.BG_SIDE,   C.FG_WHITE, C.BG_SIDE_H),
    }

    def __init__(self, parent, text, cmd=None, preset="primary",
                 icon="", small=False, w=None, **kw):
        bg, fg, hov = self.PRESETS.get(preset, self.PRESETS["primary"])
        super().__init__(parent, bg=bg, cursor="hand2", **kw)
        self._bg, self._fg, self._hov = bg, fg, hov
        self._cmd = cmd
        font = F.BTSM if small else F.BTN
        px = 12 if small else 18
        py = 5 if small else 8
        txt = f"{icon}  {text}" if icon else text
        self._lbl = tk.Label(self, text=txt, bg=bg, fg=fg, font=font,
                             cursor="hand2", padx=px, pady=py)
        if w:
            self._lbl.config(width=w)
        self._lbl.pack(fill="both", expand=True)
        for wid in (self, self._lbl):
            wid.bind("<Enter>",    self._enter)
            wid.bind("<Leave>",    self._leave)
            wid.bind("<Button-1>", self._click)

    def _enter(self, _=None):
        self.config(bg=self._hov); self._lbl.config(bg=self._hov)

    def _leave(self, _=None):
        self.config(bg=self._bg); self._lbl.config(bg=self._bg)

    def _click(self, _=None):
        if self._cmd:
            self._cmd()

    def set_text(self, t):
        self._lbl.config(text=t)


class Entry(tk.Frame):
    """Labeled entry with placeholder and focus border."""

    def __init__(self, parent, label="", ph="", show="", w=28, **kw):
        super().__init__(parent, bg=C.BG_CARD, **kw)
        if label:
            tk.Label(self, text=label, bg=C.BG_CARD, fg=C.FG_MED,
                     font=F.SMB).pack(anchor="w", pady=(0, 3))
        self._border = tk.Frame(self, bg=C.BORDER)
        self._border.pack(fill="x")
        inner = tk.Frame(self._border, bg=C.BG_CARD)
        inner.pack(fill="x", padx=1, pady=1)
        self._var = tk.StringVar()
        self._show = show
        self._ph = ph
        self._ph_on = False
        self._ent = tk.Entry(inner, textvariable=self._var, bg=C.BG_CARD,
                             fg=C.FG, font=F.BODY, bd=0, highlightthickness=0,
                             width=w, show=show, insertbackground=C.PRIMARY)
        self._ent.pack(fill="x", padx=8, pady=7)
        if ph:
            self._show_ph()
        self._ent.bind("<FocusIn>",  self._on_focus)
        self._ent.bind("<FocusOut>", self._on_blur)

    def _show_ph(self, _=None):
        if not self._var.get():
            self._ph_on = True
            self._ent.config(fg=C.FG_LIGHT, show="")
            self._var.set(self._ph)

    def _on_focus(self, _=None):
        self._border.config(bg=C.PRIMARY)
        if self._ph_on:
            self._ph_on = False
            self._var.set("")
            self._ent.config(fg=C.FG, show=self._show)

    def _on_blur(self, _=None):
        self._border.config(bg=C.BORDER)
        if not self._var.get():
            self._show_ph()

    def get(self):
        return "" if self._ph_on else self._var.get().strip()

    def set(self, v):
        self._ph_on = False
        self._var.set(v)
        self._ent.config(fg=C.FG, show=self._show)

    def clear(self):
        self._var.set("")
        if self._ph:
            self._show_ph()


class Combo(tk.Frame):
    def __init__(self, parent, label="", values=None, w=25, **kw):
        super().__init__(parent, bg=C.BG_CARD, **kw)
        if label:
            tk.Label(self, text=label, bg=C.BG_CARD, fg=C.FG_MED,
                     font=F.SMB).pack(anchor="w", pady=(0, 3))
        self._var = tk.StringVar()
        self._cb = ttk.Combobox(self, textvariable=self._var,
                                values=values or [], width=w,
                                font=F.BODY, state="readonly")
        self._cb.pack(fill="x", pady=2)
        if values:
            self._cb.current(0)

    def get(self): return self._var.get()
    def set(self, v): self._var.set(v)


class Table(tk.Frame):
    """Styled Treeview table."""

    def __init__(self, parent, cols, **kw):
        super().__init__(parent, bg=C.BG_CARD, **kw)
        s = ttk.Style()
        s.configure("T.Treeview",
                    background=C.TBL_ODD, foreground=C.FG,
                    rowheight=30, fieldbackground=C.TBL_ODD, font=F.TR)
        s.configure("T.Treeview.Heading",
                    background=C.TBL_HDR_BG, foreground=C.TBL_HDR_FG,
                    font=F.TH, relief="flat")
        s.map("T.Treeview",
              background=[("selected", C.TBL_SEL)],
              foreground=[("selected", C.FG)])
        s.map("T.Treeview.Heading",
              background=[("active", C.PRIMARY_L)])

        ids = [col["id"] for col in cols]
        self.tv = ttk.Treeview(self, columns=ids, show="headings",
                                style="T.Treeview", selectmode="browse")
        for col in cols:
            anc = col.get("anchor", "w")
            self.tv.heading(col["id"], text=col["label"], anchor=anc)
            self.tv.column(col["id"], width=col.get("w", 120),
                           anchor=anc, stretch=col.get("stretch", True))

        vsb = ttk.Scrollbar(self, orient="vertical", command=self.tv.yview)
        self.tv.configure(yscrollcommand=vsb.set)
        vsb.pack(side="right", fill="y")
        self.tv.pack(fill="both", expand=True)
        self.tv.tag_configure("even", background=C.TBL_EVEN)
        self.tv.tag_configure("odd",  background=C.TBL_ODD)

    def load(self, rows):
        for i in self.tv.get_children():
            self.tv.delete(i)
        for i, row in enumerate(rows):
            self.tv.insert("", "end", values=row, tags=("even" if i%2==0 else "odd",))

    def selected(self):
        sel = self.tv.selection()
        return self.tv.item(sel[0], "values") if sel else None


class Scroll(tk.Frame):
    """Vertically scrollable frame."""

    def __init__(self, parent, bg=None, **kw):
        bg = bg or C.BG
        super().__init__(parent, bg=bg, **kw)
        self._canvas = tk.Canvas(self, bg=bg, highlightthickness=0)
        vsb = ttk.Scrollbar(self, orient="vertical", command=self._canvas.yview)
        self.inner = tk.Frame(self._canvas, bg=bg)
        self.inner.bind("<Configure>",
                        lambda e: self._canvas.configure(scrollregion=self._canvas.bbox("all")))
        self._canvas.create_window((0, 0), window=self.inner, anchor="nw")
        self._canvas.configure(yscrollcommand=vsb.set)
        self._canvas.pack(side="left", fill="both", expand=True)
        vsb.pack(side="right", fill="y")
        self._canvas.bind("<MouseWheel>",
                          lambda e: self._canvas.yview_scroll(-1*(e.delta//120), "units"))
        self.inner.bind("<MouseWheel>",
                        lambda e: self._canvas.yview_scroll(-1*(e.delta//120), "units"))


class Toast:
    """Auto-dismiss notification bubble."""

    @staticmethod
    def show(root, msg, kind="success", ms=3000):
        colors = {"success": C.SUCCESS, "error": C.DANGER,
                  "warning": C.WARNING, "info": C.INFO}
        icons  = {"success": "✔", "error": "✖", "warning": "⚠", "info": "ℹ"}
        bg = colors.get(kind, C.INFO)
        ic = icons.get(kind, "ℹ")

        w, h = 370, 54
        rx = root.winfo_x() + root.winfo_width()  - w - 20
        ry = root.winfo_y() + root.winfo_height() - h - 50

        win = tk.Toplevel(root)
        win.overrideredirect(True)
        win.geometry(f"{w}x{h}+{rx}+{ry}")
        win.attributes("-topmost", True)

        fr = tk.Frame(win, bg=bg)
        fr.pack(fill="both", expand=True)
        tk.Label(fr, text=f"  {ic}  {msg}", bg=bg, fg=C.FG_WHITE,
                 font=F.BOLD, anchor="w", padx=12, pady=14).pack(fill="both", expand=True)
        win.after(ms, win.destroy)


def sec_header(parent, title, sub="", bg=None):
    bg = bg or C.BG
    fr = tk.Frame(parent, bg=bg)
    tk.Label(fr, text=title, bg=bg, fg=C.FG, font=F.H2).pack(anchor="w")
    if sub:
        tk.Label(fr, text=sub, bg=bg, fg=C.FG_LIGHT, font=F.BODY).pack(anchor="w", pady=(2,0))
    tk.Frame(fr, bg=C.PRIMARY, height=3).pack(fill="x", pady=(8, 0))
    return fr


def card_hdr(parent, title, bg=C.BG_CARD):
    tk.Label(parent, text=title, bg=bg, fg=C.FG, font=F.H4, padx=16, pady=10).pack(anchor="w")
    tk.Frame(parent, bg=C.DIVIDER, height=1).pack(fill="x", padx=16)


def stat_tile(parent, label, value, icon, color):
    fr = tk.Frame(parent, bg=C.BG_CARD,
                  highlightbackground=C.BORDER, highlightthickness=1)
    tk.Frame(fr, bg=color, width=5).pack(side="left", fill="y")
    body = tk.Frame(fr, bg=C.BG_CARD)
    body.pack(side="left", fill="both", expand=True, padx=16, pady=12)
    tk.Label(body, text=icon, bg=C.BG_CARD, fg=color, font=("Segoe UI", 22)).pack(anchor="w")
    tk.Label(body, text=value, bg=C.BG_CARD, fg=C.FG, font=F.STAT).pack(anchor="w")
    tk.Label(body, text=label, bg=C.BG_CARD, fg=C.FG_LIGHT, font=F.XS).pack(anchor="w")
    return fr


# ══════════════════════════════════════════════════════════════
#  LANDING PAGE
# ══════════════════════════════════════════════════════════════

class LandingPage(tk.Frame):
    def __init__(self, parent, go_login, go_register, go_courses, **kw):
        super().__init__(parent, bg=C.BG_DARK, **kw)
        self._go_login    = go_login
        self._go_register = go_register
        self._go_courses  = go_courses
        self._build()

    def _build(self):
        self._nav()
        self._hero()
        self._features()
        self._footer()

    # ── navbar ──────────────────────────────────────────────────
    def _nav(self):
        nav = tk.Frame(self, bg=C.PRIMARY_D, height=62)
        nav.pack(fill="x"); nav.pack_propagate(False)

        # Logo
        lo = tk.Frame(nav, bg=C.PRIMARY_D)
        lo.pack(side="left", padx=20, pady=10)
        tk.Label(lo, text="🎓", bg=C.PRIMARY_D, fg=C.FG_WHITE,
                 font=("Segoe UI", 22)).pack(side="left")
        tk.Label(lo, text="  EduReserve", bg=C.PRIMARY_D, fg=C.FG_WHITE,
                 font=F.LOGO).pack(side="left")

        # Right links
        ri = tk.Frame(nav, bg=C.PRIMARY_D)
        ri.pack(side="right", padx=20, pady=10)

        def nl(txt, cmd=None):
            lb = tk.Label(ri, text=txt, bg=C.PRIMARY_D, fg=C.FG_WHITE,
                          font=F.NAV, cursor="hand2", padx=10)
            lb.pack(side="left")
            lb.bind("<Enter>", lambda e: lb.config(fg=C.ACCENT_L))
            lb.bind("<Leave>", lambda e: lb.config(fg=C.FG_WHITE))
            if cmd:
                lb.bind("<Button-1>", lambda e: cmd())

        nl("Home")
        nl("Courses", self._go_courses)
        nl("Register", self._go_register)
        nl("Login",    self._go_login)
        Btn(ri, "Admin Panel", cmd=lambda: self._go_login("admin"),
            preset="accent", icon="⚙", small=True).pack(side="left", padx=(8, 0))

    # ── hero ────────────────────────────────────────────────────
    def _hero(self):
        hero = tk.Frame(self, bg=C.BG_DARK)
        hero.pack(fill="both", expand=True)

        # Gradient canvas
        canvas = tk.Canvas(hero, bg=C.BG_DARK, highlightthickness=0)
        canvas.pack(fill="both", expand=True)

        def draw(e=None):
            canvas.delete("all")
            w = canvas.winfo_width()
            h = canvas.winfo_height()
            # Gradient strips
            steps = 40
            for i in range(steps):
                t = i / steps
                r1, g1, b1 = 0x0D, 0x47, 0xA1
                r2, g2, b2 = 0x05, 0x14, 0x2E
                r = int(r1 + (r2-r1)*t)
                g = int(g1 + (g2-g1)*t)
                b = int(b1 + (b2-b1)*t)
                y1 = int(h*i/steps); y2 = int(h*(i+1)/steps)
                canvas.create_rectangle(0, y1, w, y2, fill=f"#{r:02x}{g:02x}{b:02x}", outline="")
            # Decorative circles
            canvas.create_oval(w-300, -100, w+100, 300, fill="#1565C0", outline="")
            canvas.create_oval(-120, h-220, 200, h+80, fill="#0D47A1", outline="")

            # Hero content — drawn as window items
            cx = w // 2; cy = h // 2

            # Badge frame
            badge = tk.Frame(canvas, bg="#183070")
            tk.Label(badge, text="  🌟  Professional Online Learning Platform  ",
                     bg="#183070", fg=C.ACCENT_L, font=F.SMB, padx=6, pady=4).pack()
            canvas.create_window(cx, cy - 160, window=badge, anchor="center")

            # Title
            t_lbl = tk.Label(canvas, text="Elevate Your Skills with\nOnline Course Reservation",
                             bg="#061428", fg=C.FG_WHITE, font=F.LAND, justify="center")
            canvas.create_window(cx, cy - 80, window=t_lbl, anchor="center")

            # Subtitle
            sub = tk.Label(canvas,
                           text="Discover world-class courses, reserve your spot,\nand transform your career with our curated learning experience.",
                           bg="#061428", fg=C.FG_SIDE, font=F.LSUB, justify="center")
            canvas.create_window(cx, cy + 20, window=sub, anchor="center")

            # Buttons row
            bf = tk.Frame(canvas, bg="#061428")
            Btn(bf, "Browse Courses",  cmd=self._go_courses,  preset="accent",   icon="📚").pack(side="left", padx=6)
            Btn(bf, "Get Started Free",cmd=self._go_register, preset="primary",  icon="🚀").pack(side="left", padx=6)
            Btn(bf, "Sign In",         cmd=self._go_login,    preset="outline",  icon="🔑").pack(side="left", padx=6)
            canvas.create_window(cx, cy + 110, window=bf, anchor="center")

        canvas.bind("<Configure>", draw)

    # ── features ────────────────────────────────────────────────
    def _features(self):
        sec = tk.Frame(self, bg=C.BG)
        sec.pack(fill="x")

        tk.Frame(sec, bg=C.BG, height=20).pack()
        tk.Label(sec, text="Why Choose EduReserve?", bg=C.BG, fg=C.FG, font=F.H2).pack()
        tk.Label(sec, text="Everything you need to advance your career",
                 bg=C.BG, fg=C.FG_LIGHT, font=F.BODY).pack(pady=(4, 20))

        grid = tk.Frame(sec, bg=C.BG)
        grid.pack(padx=40, pady=(0, 30))

        feats = [
            ("📚", "100+ Courses",      "Programming, Design, Cloud,\nMarketing & more."),
            ("👨‍🏫", "Expert Instructors", "Learn from industry-certified\nprofessionals."),
            ("📅", "Flexible Schedules", "Morning, evening & weekend\nsessions available."),
            ("🏆", "Certificates",       "Earn recognized certificates\nupon completion."),
            ("💬", "Live Support",       "24/7 student support via\nchat & email."),
            ("🔒", "Secure System",      "Safe enrollment and secure\ndata management."),
        ]
        for i, (icon, title, desc) in enumerate(feats):
            c, r = i % 3, i // 3
            card = tk.Frame(grid, bg=C.BG_CARD,
                            highlightbackground=C.BORDER, highlightthickness=1)
            card.grid(row=r, column=c, padx=10, pady=10, sticky="nsew",
                      ipadx=12, ipady=12)
            grid.columnconfigure(c, weight=1)
            tk.Label(card, text=icon, bg=C.BG_CARD, font=("Segoe UI", 26)).pack(pady=(14, 4))
            tk.Label(card, text=title, bg=C.BG_CARD, fg=C.FG, font=F.H4).pack()
            tk.Label(card, text=desc, bg=C.BG_CARD, fg=C.FG_MED, font=F.SM,
                     justify="center").pack(pady=(4, 14))

    # ── footer ──────────────────────────────────────────────────
    def _footer(self):
        ft = tk.Frame(self, bg=C.PRIMARY_D, height=38)
        ft.pack(fill="x"); ft.pack_propagate(False)
        tk.Label(ft, text="© 2025 EduReserve  |  Online Course Reservation System  |  All Rights Reserved",
                 bg=C.PRIMARY_D, fg=C.FG_SIDE, font=F.XS).pack(expand=True)


# ══════════════════════════════════════════════════════════════
#  AUTH VIEWS  ── Login · Register
# ══════════════════════════════════════════════════════════════

class LoginPage(tk.Frame):
    def __init__(self, parent, on_submit, on_register, on_back,
                 role_hint="student", **kw):
        super().__init__(parent, bg=C.BG, **kw)
        self._submit     = on_submit
        self._register   = on_register
        self._back       = on_back
        self._role_hint  = role_hint
        self._build()

    def _build(self):
        # Two-column layout using pack
        main = tk.Frame(self, bg=C.BG)
        main.pack(fill="both", expand=True)

        # ── Left panel ─────────────────────────────────────────
        left = tk.Frame(main, bg=C.PRIMARY, width=360)
        left.pack(side="left", fill="y")
        left.pack_propagate(False)

        inner_l = tk.Frame(left, bg=C.PRIMARY)
        inner_l.place(relx=0.5, rely=0.5, anchor="center")

        tk.Label(inner_l, text="🎓", bg=C.PRIMARY, fg=C.FG_WHITE,
                 font=("Segoe UI", 50)).pack(pady=(0, 8))
        tk.Label(inner_l, text="EduReserve", bg=C.PRIMARY, fg=C.FG_WHITE,
                 font=F.LOGO).pack()
        tk.Label(inner_l, text="Online Course Reservation\nSystem",
                 bg=C.PRIMARY, fg=C.FG_SIDE, font=F.BODY, justify="center").pack(pady=(4, 0))
        tk.Frame(inner_l, bg=C.ACCENT, height=3, width=60).pack(pady=16)

        for feat in ("✔  Reserve courses instantly",
                     "✔  Track your enrollments",
                     "✔  Manage your schedule",
                     "✔  Learn from experts"):
            tk.Label(inner_l, text=feat, bg=C.PRIMARY, fg=C.FG_WHITE,
                     font=F.SM).pack(anchor="w", pady=2)

        # ── Right panel ─────────────────────────────────────────
        right = tk.Frame(main, bg=C.BG_CARD)
        right.pack(side="left", fill="both", expand=True)

        # Back button (top-left of right panel)
        top_bar = tk.Frame(right, bg=C.BG_CARD)
        top_bar.pack(fill="x", padx=24, pady=(20, 0))
        Btn(top_bar, "← Back", cmd=self._back,
            preset="ghost", small=True).pack(side="left")

        # Centered form card
        form = tk.Frame(right, bg=C.BG_CARD)
        form.place(relx=0.5, rely=0.5, anchor="center")

        title = "Admin Login" if self._role_hint == "admin" else "Welcome Back!"
        sub   = "Access the admin panel" if self._role_hint == "admin" else "Sign in to your account"

        tk.Label(form, text=title, bg=C.BG_CARD, fg=C.FG, font=F.H2).pack(anchor="w", pady=(0, 2))
        tk.Label(form, text=sub,   bg=C.BG_CARD, fg=C.FG_LIGHT, font=F.BODY).pack(anchor="w")
        tk.Frame(form, bg=C.PRIMARY, height=3, width=50).pack(anchor="w", pady=(8, 20))

        self._u = Entry(form, label="Username", ph="Enter your username", w=30)
        self._u.pack(fill="x", pady=6)

        self._p = Entry(form, label="Password", ph="Enter your password", show="•", w=30)
        self._p.pack(fill="x", pady=6)

        tk.Frame(form, bg=C.BG_CARD, height=6).pack()
        Btn(form, "Sign In  →", cmd=self._do_login, w=30).pack(fill="x", pady=4)

        if self._role_hint != "admin":
            tk.Frame(form, bg=C.DIVIDER, height=1).pack(fill="x", pady=14)
            row = tk.Frame(form, bg=C.BG_CARD)
            row.pack()
            tk.Label(row, text="Don't have an account?",
                     bg=C.BG_CARD, fg=C.FG_MED, font=F.SM).pack(side="left")
            lnk = tk.Label(row, text="  Register now →",
                           bg=C.BG_CARD, fg=C.PRIMARY, font=F.SMB, cursor="hand2")
            lnk.pack(side="left")
            lnk.bind("<Button-1>", lambda e: self._register())

    def _do_login(self):
        u = self._u.get(); p = self._p.get()
        if not u or not p:
            Toast.show(self.winfo_toplevel(), "Please fill in all fields.", "warning")
            return
        self._submit(u, p)


class RegisterPage(tk.Frame):
    def __init__(self, parent, on_submit, on_login, on_back, **kw):
        super().__init__(parent, bg=C.BG, **kw)
        self._submit   = on_submit
        self._login    = on_login
        self._back     = on_back
        self._build()

    def _build(self):
        # Back
        top = tk.Frame(self, bg=C.BG)
        top.pack(fill="x", padx=30, pady=16)
        Btn(top, "← Back to Home", cmd=self._back, preset="ghost", small=True).pack(side="left")

        # Center card
        outer = tk.Frame(self, bg=C.BG)
        outer.pack(expand=True)

        card = tk.Frame(outer, bg=C.BG_CARD,
                        highlightbackground=C.BORDER, highlightthickness=1)
        card.pack(padx=30, pady=10, ipadx=24, ipady=20)

        # Card header
        tk.Label(card, text="🎓  Create Your Account",
                 bg=C.BG_CARD, fg=C.FG, font=F.H2).pack(pady=(0, 4))
        tk.Label(card, text="Join thousands of learners today",
                 bg=C.BG_CARD, fg=C.FG_LIGHT, font=F.BODY).pack()
        tk.Frame(card, bg=C.PRIMARY, height=3, width=50).pack(pady=12)

        # Two columns
        cols = tk.Frame(card, bg=C.BG_CARD)
        cols.pack(fill="x")
        lc = tk.Frame(cols, bg=C.BG_CARD); lc.pack(side="left", padx=(0, 10), fill="x", expand=True)
        rc = tk.Frame(cols, bg=C.BG_CARD); rc.pack(side="left", padx=(10, 0), fill="x", expand=True)

        self._name  = Entry(lc, label="Full Name *",         ph="John Doe",         w=24)
        self._email = Entry(lc, label="Email Address *",     ph="john@example.com", w=24)
        self._phone = Entry(lc, label="Phone Number",        ph="+1 234 567 8900",  w=24)
        self._user  = Entry(rc, label="Username *",          ph="johndoe_123",      w=24)
        self._pw    = Entry(rc, label="Password *",          ph="Min. 6 characters",show="•", w=24)
        self._pw2   = Entry(rc, label="Confirm Password *",  ph="Repeat password",  show="•", w=24)

        for e in (self._name, self._email, self._phone):
            e.pack(fill="x", pady=5)
        for e in (self._user, self._pw, self._pw2):
            e.pack(fill="x", pady=5)

        # Terms
        self._terms = tk.BooleanVar()
        tk.Checkbutton(card, text="I agree to the Terms of Service & Privacy Policy",
                       variable=self._terms, bg=C.BG_CARD, fg=C.FG_MED,
                       font=F.SM, activebackground=C.BG_CARD).pack(anchor="w", pady=8)

        # Buttons
        brow = tk.Frame(card, bg=C.BG_CARD)
        brow.pack(fill="x", pady=(4, 0))
        Btn(brow, "Create Account →", cmd=self._do_register, icon="🚀").pack(side="left", padx=(0, 10))
        Btn(brow, "Already have an account? Sign in",
            cmd=self._login, preset="ghost").pack(side="left")

    def _do_register(self):
        name  = self._name.get()
        email = self._email.get()
        phone = self._phone.get()
        user  = self._user.get()
        pw    = self._pw.get()
        pw2   = self._pw2.get()
        root  = self.winfo_toplevel()

        if not name:
            Toast.show(root, "Full name is required.", "error"); return
        if not email or "@" not in email:
            Toast.show(root, "Valid email is required.", "error"); return
        if not user or len(user) < 3:
            Toast.show(root, "Username must be at least 3 characters.", "error"); return
        if not pw or len(pw) < 6:
            Toast.show(root, "Password must be at least 6 characters.", "error"); return
        if pw != pw2:
            Toast.show(root, "Passwords do not match.", "error"); return
        if not self._terms.get():
            Toast.show(root, "Please accept the Terms of Service.", "error"); return

        self._submit(name, email, user, pw, phone)


# ══════════════════════════════════════════════════════════════
#  STUDENT SHELL + PAGES
# ══════════════════════════════════════════════════════════════

class StudentShell(tk.Frame):
    NAV = [
        ("🏠", "Dashboard",       "dash"),
        ("📚", "Browse Courses",  "browse"),
        ("🎬", "Video Learning",  "videos"),
        ("📋", "My Reservations", "myres"),
        ("👤", "Profile",         "profile"),
    ]

    def __init__(self, parent, user, db, on_logout, **kw):
        super().__init__(parent, bg=C.BG, **kw)
        self.user = user
        self.db   = db
        self._logout = on_logout
        self._page   = None
        self._btns   = {}
        self._build()
        self.go("dash")

    def _build(self):
        self._header()
        body = tk.Frame(self, bg=C.BG)
        body.pack(fill="both", expand=True)
        self._sidebar(body)
        self._area = tk.Frame(body, bg=C.BG)
        self._area.pack(side="left", fill="both", expand=True)

    def _header(self):
        hdr = tk.Frame(self, bg=C.BG_HDR, height=60)
        hdr.pack(fill="x"); hdr.pack_propagate(False)

        logo = tk.Frame(hdr, bg=C.BG_HDR, width=230)
        logo.pack(side="left", fill="y"); logo.pack_propagate(False)
        tk.Label(logo, text="🎓 EduReserve", bg=C.BG_HDR,
                 fg=C.FG_WHITE, font=F.LOGO).pack(side="left", padx=16, pady=10)

        ri = tk.Frame(hdr, bg=C.BG_HDR)
        ri.pack(side="right", fill="y", padx=20)
        tk.Label(ri, text=f"👋  {self.user['full_name']}", bg=C.BG_HDR,
                 fg=C.FG_WHITE, font=F.BOLD).pack(side="left", padx=10)
        Btn(ri, "Logout", cmd=self._logout, preset="danger",
            icon="⏻", small=True).pack(side="left")

    def _sidebar(self, parent):
        sb = tk.Frame(parent, bg=C.BG_SIDE, width=230)
        sb.pack(side="left", fill="y"); sb.pack_propagate(False)

        # User pill
        info = tk.Frame(sb, bg=C.BG_SIDE)
        info.pack(fill="x", padx=14, pady=16)
        tk.Label(info, text="👤", bg=C.BG_SIDE, fg=C.FG_WHITE,
                 font=("Segoe UI", 22)).pack(side="left")
        ri = tk.Frame(info, bg=C.BG_SIDE)
        ri.pack(side="left", padx=8)
        tk.Label(ri, text=self.user["full_name"], bg=C.BG_SIDE,
                 fg=C.FG_WHITE, font=F.SMB).pack(anchor="w")
        tk.Label(ri, text="Student", bg=C.BG_SIDE, fg=C.FG_SIDE, font=F.XS).pack(anchor="w")
        tk.Frame(sb, bg=C.PRIMARY, height=1).pack(fill="x", padx=14)
        tk.Label(sb, text="NAVIGATION", bg=C.BG_SIDE, fg=C.FG_SIDE,
                 font=F.XS, padx=14).pack(anchor="w", pady=(10, 4))

        for icon, label, key in self.NAV:
            self._nav_item(sb, icon, label, key)

        tk.Frame(sb, bg=C.BG_SIDE).pack(fill="both", expand=True)
        tk.Frame(sb, bg=C.PRIMARY, height=1).pack(fill="x", padx=14)
        Btn(sb, "Sign Out", cmd=self._logout, preset="side",
            icon="⏻").pack(fill="x", padx=12, pady=12)

    def _nav_item(self, parent, icon, label, key):
        fr = tk.Frame(parent, bg=C.BG_SIDE, cursor="hand2")
        fr.pack(fill="x", pady=1)
        row = tk.Frame(fr, bg=C.BG_SIDE, cursor="hand2")
        row.pack(fill="x", padx=10, pady=4)
        ik = tk.Label(row, text=icon, bg=C.BG_SIDE, fg=C.FG_SIDE,
                      font=("Segoe UI", 13), cursor="hand2")
        ik.pack(side="left")
        lbl = tk.Label(row, text=f"  {label}", bg=C.BG_SIDE, fg=C.FG_SIDE,
                       font=F.NAV, cursor="hand2")
        lbl.pack(side="left")
        self._btns[key] = (fr, row, ik, lbl)
        for w in (fr, row, ik, lbl):
            w.bind("<Button-1>", lambda e, k=key: self.go(k))
            w.bind("<Enter>",  lambda e, f=fr, r=row, i=ik, l=lbl: [x.config(bg=C.BG_SIDE_H) for x in (f,r,i,l)])
            w.bind("<Leave>",  lambda e, k=key: self._reset_item(k))

    def _reset_item(self, key):
        active = key == self._page
        bg = C.PRIMARY_D if active else C.BG_SIDE
        fg = C.FG_WHITE  if active else C.FG_SIDE
        for w in self._btns[key]:
            w.config(bg=bg)
        self._btns[key][3].config(fg=fg)  # label fg

    def _set_active(self, key):
        for k in self._btns:
            self._reset_item(k)
        if key in self._btns:
            fr, row, ik, lbl = self._btns[key]
            for w in (fr, row, ik, lbl):
                w.config(bg=C.PRIMARY_D)
            lbl.config(fg=C.FG_WHITE)

    def go(self, key):
        self._page = key
        self._set_active(key)
        for w in self._area.winfo_children():
            w.destroy()
        if   key == "dash":    StudentDash(self._area,    self.user, self.db, lambda: self.go("browse")).pack(fill="both", expand=True)
        elif key == "browse":  CourseBrowser(self._area,  self.user, self.db).pack(fill="both", expand=True)
        elif key == "videos":  VideoLearning(self._area,  self.user, self.db).pack(fill="both", expand=True)
        elif key == "myres":   MyReservations(self._area, self.user, self.db).pack(fill="both", expand=True)
        elif key == "profile": ProfilePage(self._area,    self.user, self.db).pack(fill="both", expand=True)


# ── Student Dashboard ───────────────────────────────────────

class StudentDash(tk.Frame):
    def __init__(self, parent, user, db, on_browse, **kw):
        super().__init__(parent, bg=C.BG, **kw)
        self.user = user; self.db = db; self._browse = on_browse
        self._build()

    def _build(self):
        sc = Scroll(self); sc.pack(fill="both", expand=True)
        p  = sc.inner; p.config(padx=32, pady=16)

        sec_header(p, f"Welcome back, {self.user['full_name'].split()[0]}! 👋",
                   "Here's your learning overview").pack(fill="x", pady=(0, 18))

        res  = self.db.my_reservations(self.user["id"])
        all_ = self.db.get_courses("active")

        # Stats row
        sr = tk.Frame(p, bg=C.BG); sr.pack(fill="x", pady=(0, 18))
        sr.columnconfigure((0,1,2,3), weight=1)
        tiles_data = [
            ("Enrolled Courses", str(len(res)),         "📚", C.PRIMARY),
            ("Available Courses",str(len(all_)),        "🎯", C.ACCENT),
            ("Learning Hours",   str(len(res)*24),      "⏱",  C.SUCCESS),
            ("Certificates",     "0",                   "🏆", C.WARNING),
        ]
        for i, (lbl, val, ic, col) in enumerate(tiles_data):
            stat_tile(sr, lbl, val, ic, col).grid(row=0, column=i, padx=8, sticky="nsew")

        # Two cols
        cols = tk.Frame(p, bg=C.BG); cols.pack(fill="both", expand=True)
        lc = tk.Frame(cols, bg=C.BG); lc.pack(side="left", fill="both", expand=True, padx=(0,8))
        rc = tk.Frame(cols, bg=C.BG); rc.pack(side="left", fill="both", expand=True, padx=(8,0))

        # Recent enrollments card
        card1 = tk.Frame(lc, bg=C.BG_CARD,
                          highlightbackground=C.BORDER, highlightthickness=1)
        card1.pack(fill="both", expand=True)
        card_hdr(card1, "📋 My Recent Enrollments")
        if res:
            for r in res[:6]:
                self._res_row(card1, r)
        else:
            tk.Label(card1, text="No enrollments yet.",
                     bg=C.BG_CARD, fg=C.FG_LIGHT, font=F.BODY).pack(pady=20)
            Btn(card1, "Browse Courses", cmd=self._browse, preset="primary",
                icon="📚").pack(pady=8)

        # Popular card
        card2 = tk.Frame(rc, bg=C.BG_CARD,
                          highlightbackground=C.BORDER, highlightthickness=1)
        card2.pack(fill="both", expand=True)
        card_hdr(card2, "🔥 Popular Courses")
        for c in all_[:6]:
            self._course_mini(card2, c)

    def _res_row(self, p, r):
        row = tk.Frame(p, bg=C.BG_CARD); row.pack(fill="x", padx=16, pady=3)
        tk.Label(row, text="📗", bg=C.BG_CARD, font=("Segoe UI", 13)).pack(side="left")
        info = tk.Frame(row, bg=C.BG_CARD); info.pack(side="left", padx=8)
        tk.Label(info, text=r["title"], bg=C.BG_CARD, fg=C.FG, font=F.SMB).pack(anchor="w")
        tk.Label(info, text=f"{r['instructor']} · {r.get('schedule') or 'N/A'}",
                 bg=C.BG_CARD, fg=C.FG_LIGHT, font=F.XS).pack(anchor="w")
        tk.Frame(p, bg=C.DIVIDER, height=1).pack(fill="x", padx=16)

    def _course_mini(self, p, c):
        row = tk.Frame(p, bg=C.BG_CARD); row.pack(fill="x", padx=16, pady=3)
        tk.Label(row, text="🎯", bg=C.BG_CARD, font=("Segoe UI", 13)).pack(side="left")
        info = tk.Frame(row, bg=C.BG_CARD); info.pack(side="left", padx=8, fill="x", expand=True)
        tk.Label(info, text=c["title"], bg=C.BG_CARD, fg=C.FG, font=F.SMB).pack(anchor="w")
        tk.Label(info, text=f"${c['price']:.0f} · {c['duration']}",
                 bg=C.BG_CARD, fg=C.FG_LIGHT, font=F.XS).pack(anchor="w")
        tk.Label(row, text=f"{c['enrolled']}/{c['capacity']}",
                 bg=C.BG_CARD, fg=C.FG_MED, font=F.XS).pack(side="right")
        tk.Frame(p, bg=C.DIVIDER, height=1).pack(fill="x", padx=16)


# ── Course Browser ───────────────────────────────────────────

class CourseBrowser(tk.Frame):
    CAT_COLORS = {
        "Programming": C.PRIMARY,   "Web Dev":     C.ACCENT,
        "Data Science":C.SUCCESS,   "Design":      C.WARNING,
        "Cloud":       C.INFO,      "Security":    C.DANGER,
        "Mobile":      C.PRIMARY_L, "Marketing":   C.SUCCESS_L,
    }

    def __init__(self, parent, user, db, **kw):
        super().__init__(parent, bg=C.BG, **kw)
        self.user = user; self.db = db; self._courses = []
        self._build(); self._load()

    def _build(self):
        top = tk.Frame(self, bg=C.BG, padx=32, pady=16)
        top.pack(fill="x")
        sec_header(top, "Browse Courses", "Find and enroll in your perfect course").pack(fill="x")

        # Filter bar
        fbar = tk.Frame(self, bg=C.BG_CARD,
                         highlightbackground=C.BORDER, highlightthickness=1)
        fbar.pack(fill="x", padx=32, pady=(0, 8))
        fi = tk.Frame(fbar, bg=C.BG_CARD); fi.pack(fill="x", padx=12, pady=8)

        self._search = Entry(fi, ph="Search courses, instructors...", w=32)
        self._search.pack(side="left", padx=(0, 10))
        self._cat = Combo(fi, values=["All Categories","Programming","Web Dev","Data Science",
                                       "Design","Cloud","Security","Mobile","Marketing"], w=18)
        self._cat.pack(side="left", padx=(0, 10))
        Btn(fi, "Search", cmd=self._filter, preset="primary", icon="🔍", small=True).pack(side="left", padx=(0, 6))
        Btn(fi, "Reset",  cmd=self._load,   preset="ghost",   icon="↺",  small=True).pack(side="left")
        self._count = tk.Label(fi, text="", bg=C.BG_CARD, fg=C.FG_LIGHT, font=F.SM)
        self._count.pack(side="right")

        sc = Scroll(self); sc.pack(fill="both", expand=True, padx=32, pady=(0,16))
        self._grid = sc.inner

    def _load(self):
        self._courses = self.db.get_courses("active")
        self._render(self._courses)

    def _filter(self):
        kw  = self._search.get().lower()
        cat = self._cat.get()
        res = [c for c in self._courses
               if (kw in c["title"].lower() or kw in c["instructor"].lower()
                   or kw in c.get("description","").lower())
               and (cat == "All Categories" or c["category"] == cat)]
        self._render(res)

    def _render(self, courses):
        for w in self._grid.winfo_children():
            w.destroy()
        self._count.config(text=f"{len(courses)} course(s) found")
        if not courses:
            tk.Label(self._grid, text="No courses found.", bg=C.BG,
                     fg=C.FG_LIGHT, font=F.BODY).pack(pady=30)
            return
        for i, c in enumerate(courses):
            row, col = divmod(i, 3)
            card = self._make_card(self._grid, c)
            card.grid(row=row, column=col, padx=8, pady=8, sticky="nsew")
            self._grid.columnconfigure(col, weight=1)

    def _make_card(self, parent, c):
        color = self.CAT_COLORS.get(c["category"], C.PRIMARY)
        card  = tk.Frame(parent, bg=C.BG_CARD,
                         highlightbackground=C.BORDER, highlightthickness=1)
        # Stripe
        tk.Frame(card, bg=color, height=5).pack(fill="x")
        body = tk.Frame(card, bg=C.BG_CARD)
        body.pack(fill="both", expand=True, padx=14, pady=10)

        # Category pill
        pill = tk.Frame(body, bg=color); pill.pack(anchor="w", pady=(0,8))
        tk.Label(pill, text=f"  {c['category']}  ", bg=color, fg=C.FG_WHITE, font=F.XS).pack()

        tk.Label(body, text=c["title"], bg=C.BG_CARD, fg=C.FG, font=F.H4,
                 wraplength=200, justify="left").pack(anchor="w")
        tk.Label(body, text=f"👤  {c['instructor']}", bg=C.BG_CARD, fg=C.FG_MED,
                 font=F.SM).pack(anchor="w", pady=2)
        tk.Frame(body, bg=C.DIVIDER, height=1).pack(fill="x", pady=6)

        for ic, val in [("⏱", c["duration"]),
                        ("📅", c.get("schedule") or "Flexible"),
                        ("👥", f"{c['enrolled']}/{c['capacity']} seats")]:
            tk.Label(body, text=f"{ic}  {val}", bg=C.BG_CARD,
                     fg=C.FG_MED, font=F.XS).pack(anchor="w", pady=1)

        if c.get("description"):
            tk.Label(body, text=c["description"][:75]+"...", bg=C.BG_CARD,
                     fg=C.FG_LIGHT, font=F.XS, wraplength=200, justify="left").pack(anchor="w", pady=4)

        tk.Frame(body, bg=C.DIVIDER, height=1).pack(fill="x", pady=6)

        foot = tk.Frame(body, bg=C.BG_CARD); foot.pack(fill="x")
        tk.Label(foot, text=f"${c['price']:.2f}", bg=C.BG_CARD,
                 fg=C.PRIMARY, font=F.H4).pack(side="left")

        enrolled = self.db.is_enrolled(self.user["id"], c["id"])
        full     = c["enrolled"] >= c["capacity"]

        if enrolled:
            Btn(foot, "Enrolled ✔", preset="success", small=True).pack(side="right")
        elif full:
            Btn(foot, "Course Full", preset="ghost",   small=True).pack(side="right")
        else:
            Btn(foot, "Enroll Now",
                cmd=lambda cid=c["id"], ctitle=c["title"], cprice=c["price"], cdur=c["duration"]:
                    self._enroll(cid, ctitle, cprice, cdur),
                preset="primary", small=True).pack(side="right")
        return card

    def _enroll(self, cid, title, price, dur):
        if not messagebox.askyesno("Confirm Enrollment",
                                   f"Enroll in:\n\n  {title}\n\nPrice: ${price:.2f}  |  Duration: {dur}\n\nProceed?",
                                   parent=self):
            return
        ok, msg = self.db.enroll(self.user["id"], cid)
        Toast.show(self.winfo_toplevel(), msg, "success" if ok else "error")
        if ok:
            self._load()


# ── Video Learning ───────────────────────────────────────────

class VideoLearning(tk.Frame):
    """Student video library — browse, filter and watch sample videos."""

    CAT_COLORS = {
        "Programming": C.PRIMARY,   "Web Dev":     C.ACCENT,
        "Data Science":C.SUCCESS,   "Design":      C.WARNING,
        "Cloud":       C.INFO,      "Security":    C.DANGER,
        "Mobile":      C.PRIMARY_L, "Marketing":   C.SUCCESS_L,
    }
    LEVEL_COLORS = {
        "Beginner":     ("#E8F5E9", "#2E7D32"),
        "Intermediate": ("#FFF3E0", "#E65100"),
        "Advanced":     ("#FFEBEE", "#C62828"),
    }

    def __init__(self, parent, user, db, **kw):
        super().__init__(parent, bg=C.BG, **kw)
        self.user = user
        self.db   = db
        self._all_videos = []
        self._build()
        self._load()

    def _build(self):
        # ── Page header ────────────────────────────────────────
        top = tk.Frame(self, bg=C.BG, padx=32, pady=16)
        top.pack(fill="x")
        sec_header(top, "🎬  Video Learning Library",
                   "Watch free sample lessons — click any video to open in your browser").pack(fill="x")

        # ── Info banner ────────────────────────────────────────
        banner = tk.Frame(self, bg="#E3F2FD",
                          highlightbackground="#90CAF9", highlightthickness=1)
        banner.pack(fill="x", padx=32, pady=(0, 8))
        binner = tk.Frame(banner, bg="#E3F2FD")
        binner.pack(fill="x", padx=16, pady=10)
        tk.Label(binner, text="ℹ️  Videos open on YouTube in your default web browser.",
                 bg="#E3F2FD", fg="#1565C0", font=F.SMB).pack(side="left")
        tk.Label(binner, text="Internet connection required.",
                 bg="#E3F2FD", fg="#1976D2", font=F.SM).pack(side="left", padx=12)

        # ── Filter bar ─────────────────────────────────────────
        fbar = tk.Frame(self, bg=C.BG_CARD,
                        highlightbackground=C.BORDER, highlightthickness=1)
        fbar.pack(fill="x", padx=32, pady=(0, 8))
        fi = tk.Frame(fbar, bg=C.BG_CARD)
        fi.pack(fill="x", padx=12, pady=8)

        self._search = Entry(fi, ph="Search videos...", w=30)
        self._search.pack(side="left", padx=(0, 10))

        self._cat_var = Combo(fi, values=["All Categories","Programming","Web Dev",
                                           "Data Science","Design","Cloud",
                                           "Security","Mobile","Marketing"], w=18)
        self._cat_var.pack(side="left", padx=(0, 10))

        self._lvl_var = Combo(fi, values=["All Levels","Beginner","Intermediate","Advanced"], w=14)
        self._lvl_var.pack(side="left", padx=(0, 10))

        Btn(fi, "Search", cmd=self._filter, preset="primary", icon="🔍", small=True).pack(side="left", padx=(0,6))
        Btn(fi, "Reset",  cmd=self._load,   preset="ghost",   icon="↺",  small=True).pack(side="left")

        self._count_lbl = tk.Label(fi, text="", bg=C.BG_CARD, fg=C.FG_LIGHT, font=F.SM)
        self._count_lbl.pack(side="right")

        # ── Scrollable video grid ──────────────────────────────
        sc = Scroll(self)
        sc.pack(fill="both", expand=True, padx=32, pady=(0, 16))
        self._grid = sc.inner

    def _load(self):
        self._all_videos = self.db.get_videos()
        self._render(self._all_videos)

    def _filter(self):
        kw  = self._search.get().lower()
        cat = self._cat_var.get()
        lvl = self._lvl_var.get()
        res = [v for v in self._all_videos
               if (kw in v["title"].lower() or kw in v.get("description","").lower()
                   or kw in v.get("category","").lower())
               and (cat in ("All Categories", v["category"]))
               and (lvl in ("All Levels", v["level"]))]
        self._render(res)

    def _render(self, videos):
        for w in self._grid.winfo_children():
            w.destroy()
        self._count_lbl.config(text=f"{len(videos)} video(s) found")

        if not videos:
            tk.Label(self._grid, text="No videos found matching your search.",
                     bg=C.BG, fg=C.FG_LIGHT, font=F.BODY).pack(pady=40)
            return

        # 3-column grid
        cols = 3
        for i, v in enumerate(videos):
            row_i, col_i = divmod(i, cols)
            card = self._make_card(self._grid, v)
            card.grid(row=row_i, column=col_i, padx=8, pady=8, sticky="nsew")
            self._grid.columnconfigure(col_i, weight=1)

    def _make_card(self, parent, v):
        color     = self.CAT_COLORS.get(v["category"], C.PRIMARY)
        lvl_bg, lvl_fg = self.LEVEL_COLORS.get(v["level"], ("#F5F5F5","#333"))

        card = tk.Frame(parent, bg=C.BG_CARD,
                        highlightbackground=C.BORDER, highlightthickness=1,
                        cursor="hand2")

        # ── Top colour stripe ───────────────────────────────
        tk.Frame(card, bg=color, height=5).pack(fill="x")

        # ── Thumbnail area (play button placeholder) ────────
        thumb = tk.Frame(card, bg=color, height=120)
        thumb.pack(fill="x")
        thumb.pack_propagate(False)

        # Big play button centred on thumbnail
        play_outer = tk.Frame(thumb, bg="white", width=56, height=56)
        play_outer.place(relx=0.5, rely=0.5, anchor="center")
        play_outer.pack_propagate(False)
        play_lbl = tk.Label(play_outer, text="▶", bg="white", fg=color,
                            font=("Segoe UI", 22, "bold"), cursor="hand2")
        play_lbl.place(relx=0.55, rely=0.5, anchor="center")

        # Duration badge (top-right)
        if v.get("duration"):
            dur_fr = tk.Frame(thumb, bg="#000000")
            dur_fr.place(relx=1.0, rely=0.0, anchor="ne", x=-6, y=6)
            tk.Label(dur_fr, text=f"  {v['duration']}  ", bg="#000000",
                     fg="white", font=F.XS).pack(padx=2, pady=2)

        # Category badge (top-left)
        cat_fr = tk.Frame(thumb, bg=color)
        cat_fr.place(x=6, y=6)
        tk.Label(cat_fr, text=f"  {v['category']}  ", bg=color,
                 fg="white", font=F.XS).pack(padx=2, pady=2)

        # ── Card body ────────────────────────────────────────
        body = tk.Frame(card, bg=C.BG_CARD)
        body.pack(fill="both", expand=True, padx=14, pady=10)

        # Level pill
        lvl_fr = tk.Frame(body, bg=lvl_bg)
        lvl_fr.pack(anchor="w", pady=(0, 6))
        tk.Label(lvl_fr, text=f"  {v['level']}  ", bg=lvl_bg,
                 fg=lvl_fg, font=F.XS).pack(padx=2, pady=2)

        # Title
        tk.Label(body, text=v["title"], bg=C.BG_CARD, fg=C.FG,
                 font=F.H4, wraplength=210, justify="left").pack(anchor="w")

        # Description
        desc = (v.get("description") or "")[:80]
        if len(v.get("description","")) > 80:
            desc += "..."
        if desc:
            tk.Label(body, text=desc, bg=C.BG_CARD, fg=C.FG_LIGHT,
                     font=F.XS, wraplength=210, justify="left").pack(anchor="w", pady=(4, 0))

        tk.Frame(body, bg=C.DIVIDER, height=1).pack(fill="x", pady=8)

        # Watch button
        def open_video(url=v["youtube_url"], title=v["title"]):
            self._open_video(url, title)

        watch_btn = Btn(body, "▶  Watch on YouTube",
                        cmd=open_video, preset="primary", small=True)
        watch_btn.pack(fill="x")

        # Also make entire thumbnail clickable
        for w in (thumb, play_outer, play_lbl):
            w.bind("<Button-1>", lambda e, url=v["youtube_url"], t=v["title"]: self._open_video(url, t))

        return card

    def _open_video(self, url, title):
        """Open YouTube video in the system default browser."""
        try:
            webbrowser.open(url)
            Toast.show(self.winfo_toplevel(),
                       f"Opening: {title[:40]}...", "info")
        except Exception as ex:
            Toast.show(self.winfo_toplevel(),
                       f"Could not open browser: {ex}", "error")


# ── My Reservations ──────────────────────────────────────────

class MyReservations(tk.Frame):
    def __init__(self, parent, user, db, **kw):
        super().__init__(parent, bg=C.BG, **kw)
        self.user = user; self.db = db; self._rows = []
        self._build(); self._load()

    def _build(self):
        top = tk.Frame(self, bg=C.BG, padx=32, pady=16)
        top.pack(fill="x")
        sec_header(top, "My Reservations", "Manage your course enrollments").pack(fill="x")

        bar = tk.Frame(self, bg=C.BG_CARD,
                        highlightbackground=C.BORDER, highlightthickness=1)
        bar.pack(fill="x", padx=32, pady=(0, 8))
        bi = tk.Frame(bar, bg=C.BG_CARD); bi.pack(fill="x", padx=12, pady=8)
        Btn(bi, "Cancel Selected", cmd=self._cancel, preset="danger", icon="🗑", small=True).pack(side="left", padx=(0,8))
        Btn(bi, "Refresh",         cmd=self._load,   preset="ghost",  icon="↺", small=True).pack(side="left")
        self._cnt = tk.Label(bi, text="", bg=C.BG_CARD, fg=C.FG_LIGHT, font=F.SM)
        self._cnt.pack(side="right")

        cols = [
            {"id":"title",       "label":"Course Title",   "w":220},
            {"id":"instructor",  "label":"Instructor",     "w":140},
            {"id":"category",    "label":"Category",       "w":110},
            {"id":"duration",    "label":"Duration",       "w":90},
            {"id":"schedule",    "label":"Schedule",       "w":170},
            {"id":"price",       "label":"Price ($)",      "w":80, "anchor":"e"},
            {"id":"status",      "label":"Status",         "w":90},
            {"id":"date",        "label":"Reserved On",    "w":140},
        ]
        fr = tk.Frame(self, bg=C.BG, padx=32, pady=(0, 16))
        fr.pack(fill="both", expand=True)
        self._tbl = Table(fr, cols); self._tbl.pack(fill="both", expand=True)

    def _load(self):
        self._rows = self.db.my_reservations(self.user["id"])
        rows = [(r["title"], r["instructor"], r["category"], r["duration"],
                 r.get("schedule") or "N/A", f"${r['price']:.2f}",
                 r["rstatus"].upper(), r["reserved_at"][:16])
                for r in self._rows]
        self._tbl.load(rows)
        self._cnt.config(text=f"{len(self._rows)} enrollment(s)")

    def _cancel(self):
        vals = self._tbl.selected()
        if not vals:
            Toast.show(self.winfo_toplevel(), "Select a course first.", "warning"); return
        title = vals[0]
        r = next((x for x in self._rows if x["title"] == title), None)
        if not r: return
        if not messagebox.askyesno("Cancel Enrollment",
                                   f"Cancel enrollment in:\n\n  {title}\n\nThis cannot be undone.",
                                   parent=self):
            return
        ok, msg = self.db.cancel(self.user["id"], r["cid"])
        Toast.show(self.winfo_toplevel(), msg, "success" if ok else "error")
        if ok: self._load()


# ── Profile ──────────────────────────────────────────────────

class ProfilePage(tk.Frame):
    def __init__(self, parent, user, db, **kw):
        super().__init__(parent, bg=C.BG, **kw)
        self.user = user; self.db = db
        self._build()

    def _build(self):
        sc = Scroll(self); sc.pack(fill="both", expand=True)
        p  = sc.inner; p.config(padx=32, pady=16)
        sec_header(p, "My Profile", "Manage your account details").pack(fill="x", pady=(0, 18))

        # Avatar card
        av_card = tk.Frame(p, bg=C.BG_CARD,
                            highlightbackground=C.BORDER, highlightthickness=1)
        av_card.pack(fill="x", pady=(0, 14))
        av_body = tk.Frame(av_card, bg=C.BG_CARD)
        av_body.pack(fill="x", padx=20, pady=16)
        circle = tk.Frame(av_body, bg=C.PRIMARY, width=68, height=68)
        circle.pack(side="left"); circle.pack_propagate(False)
        tk.Label(circle, text=self.user["full_name"][0].upper(),
                 bg=C.PRIMARY, fg=C.FG_WHITE,
                 font=("Segoe UI", 26, "bold")).place(relx=0.5, rely=0.5, anchor="center")
        info = tk.Frame(av_body, bg=C.BG_CARD)
        info.pack(side="left", padx=16)
        tk.Label(info, text=self.user["full_name"], bg=C.BG_CARD, fg=C.FG, font=F.H3).pack(anchor="w")
        tk.Label(info, text=f"@{self.user['username']}", bg=C.BG_CARD, fg=C.FG_LIGHT, font=F.BODY).pack(anchor="w")
        tk.Label(info, text=self.user["email"], bg=C.BG_CARD, fg=C.FG_MED, font=F.SM).pack(anchor="w")
        pill = tk.Frame(av_body, bg="#E8F5E9"); pill.pack(side="right")
        tk.Label(pill, text="  ● Active Student  ", bg="#E8F5E9",
                 fg=C.SUCCESS, font=F.SMB, padx=4, pady=3).pack()

        # Edit card
        ed = tk.Frame(p, bg=C.BG_CARD,
                       highlightbackground=C.BORDER, highlightthickness=1)
        ed.pack(fill="x", pady=(0, 14))
        card_hdr(ed, "✏  Edit Profile Information")
        eb = tk.Frame(ed, bg=C.BG_CARD); eb.pack(fill="x", padx=20, pady=12)
        row1 = tk.Frame(eb, bg=C.BG_CARD); row1.pack(fill="x")
        self._en  = Entry(row1, label="Full Name", w=28); self._en.set(self.user["full_name"])
        self._ee  = Entry(row1, label="Email",     w=28); self._ee.set(self.user["email"])
        self._en.pack(side="left", padx=(0, 12), fill="x", expand=True)
        self._ee.pack(side="left", fill="x", expand=True)
        self._ep = Entry(eb, label="Phone", w=28); self._ep.set(self.user.get("phone") or "")
        self._ep.pack(fill="x", pady=8)
        Btn(eb, "Save Changes", cmd=self._save, icon="💾", small=True).pack(anchor="w")

        # Password card
        pw = tk.Frame(p, bg=C.BG_CARD,
                       highlightbackground=C.BORDER, highlightthickness=1)
        pw.pack(fill="x")
        card_hdr(pw, "🔒  Change Password")
        pb = tk.Frame(pw, bg=C.BG_CARD); pb.pack(fill="x", padx=20, pady=12)
        pr = tk.Frame(pb, bg=C.BG_CARD); pr.pack(fill="x")
        self._old = Entry(pr, label="Current Password", show="•", w=22)
        self._new = Entry(pr, label="New Password",     show="•", w=22)
        self._nw2 = Entry(pr, label="Confirm New",      show="•", w=22)
        for e in (self._old, self._new, self._nw2):
            e.pack(side="left", padx=(0, 12))
        Btn(pb, "Update Password", cmd=self._changepw, preset="warning", icon="🔑", small=True).pack(anchor="w", pady=8)

    def _save(self):
        n = self._en.get(); e = self._ee.get(); ph = self._ep.get()
        if not n or not e:
            Toast.show(self.winfo_toplevel(), "Name and email required.", "error"); return
        ok, msg = self.db.update_user(self.user["id"], n, e, ph)
        if ok:
            self.user["full_name"] = n; self.user["email"] = e
        Toast.show(self.winfo_toplevel(), msg, "success" if ok else "error")

    def _changepw(self):
        old = self._old.get(); new = self._new.get(); nw2 = self._nw2.get()
        if not old or not new:
            Toast.show(self.winfo_toplevel(), "Fill in all password fields.", "error"); return
        if new != nw2:
            Toast.show(self.winfo_toplevel(), "New passwords don't match.", "error"); return
        if len(new) < 6:
            Toast.show(self.winfo_toplevel(), "Password must be 6+ characters.", "error"); return
        ok, msg = self.db.change_password(self.user["id"], old, new)
        Toast.show(self.winfo_toplevel(), msg, "success" if ok else "error")
        if ok:
            self._old.clear(); self._new.clear(); self._nw2.clear()


# ══════════════════════════════════════════════════════════════
#  ADMIN SHELL + PAGES
# ══════════════════════════════════════════════════════════════

class AdminShell(tk.Frame):
    NAV = [
        ("📊", "Dashboard",        "dash"),
        ("📚", "Manage Courses",   "courses"),
        ("🎬", "Manage Videos",    "videos"),
        ("👥", "All Students",     "students"),
        ("📋", "All Reservations", "reservations"),
    ]

    def __init__(self, parent, user, db, on_logout, **kw):
        super().__init__(parent, bg=C.BG, **kw)
        self.user = user; self.db = db; self._logout = on_logout
        self._page = None; self._btns = {}
        self._build(); self.go("dash")

    def _build(self):
        self._header()
        body = tk.Frame(self, bg=C.BG); body.pack(fill="both", expand=True)
        self._sidebar(body)
        self._area = tk.Frame(body, bg=C.BG)
        self._area.pack(side="left", fill="both", expand=True)

    def _header(self):
        hdr = tk.Frame(self, bg=C.BG_DARK, height=60)
        hdr.pack(fill="x"); hdr.pack_propagate(False)
        logo = tk.Frame(hdr, bg=C.BG_DARK, width=230)
        logo.pack(side="left", fill="y"); logo.pack_propagate(False)
        tk.Label(logo, text="⚙️ Admin Panel", bg=C.BG_DARK,
                 fg=C.FG_WHITE, font=F.LOGO).pack(side="left", padx=16, pady=10)
        ri = tk.Frame(hdr, bg=C.BG_DARK); ri.pack(side="right", fill="y", padx=20)
        pill = tk.Frame(ri, bg=C.DANGER); pill.pack(side="left", padx=(0,12))
        tk.Label(pill, text="  ADMIN  ", bg=C.DANGER, fg=C.FG_WHITE, font=F.XS).pack(padx=2, pady=5)
        tk.Label(ri, text=self.user["full_name"], bg=C.BG_DARK,
                 fg=C.FG_WHITE, font=F.BOLD).pack(side="left", padx=6)
        Btn(ri, "Logout", cmd=self._logout, preset="danger", icon="⏻", small=True).pack(side="left")

    def _sidebar(self, parent):
        sb = tk.Frame(parent, bg=C.BG_DARK, width=230)
        sb.pack(side="left", fill="y"); sb.pack_propagate(False)
        brand = tk.Frame(sb, bg=C.BG_DARK); brand.pack(fill="x", padx=14, pady=14)
        tk.Label(brand, text="🎓 EduReserve", bg=C.BG_DARK, fg=C.FG_WHITE, font=F.LOGO).pack(anchor="w")
        tk.Label(brand, text="Administration", bg=C.BG_DARK, fg=C.FG_SIDE, font=F.XS).pack(anchor="w")
        tk.Frame(sb, bg=C.PRIMARY, height=1).pack(fill="x", padx=14)
        tk.Label(sb, text="MAIN MENU", bg=C.BG_DARK, fg=C.FG_SIDE, font=F.XS, padx=14).pack(anchor="w", pady=(10,4))
        for icon, label, key in self.NAV:
            self._nav_item(sb, icon, label, key)
        tk.Frame(sb, bg=C.BG_DARK).pack(fill="both", expand=True)
        tk.Frame(sb, bg=C.PRIMARY, height=1).pack(fill="x", padx=14)
        Btn(sb, "Sign Out", cmd=self._logout, preset="side", icon="⏻").pack(fill="x", padx=12, pady=12)

    def _nav_item(self, parent, icon, label, key):
        fr  = tk.Frame(parent, bg=C.BG_DARK, cursor="hand2")
        fr.pack(fill="x", pady=1)
        row = tk.Frame(fr, bg=C.BG_DARK, cursor="hand2")
        row.pack(fill="x", padx=10, pady=4)
        ik  = tk.Label(row, text=icon, bg=C.BG_DARK, fg=C.FG_SIDE,
                       font=("Segoe UI", 13), cursor="hand2")
        ik.pack(side="left")
        lbl = tk.Label(row, text=f"  {label}", bg=C.BG_DARK,
                       fg=C.FG_SIDE, font=F.NAV, cursor="hand2")
        lbl.pack(side="left")
        self._btns[key] = (fr, row, ik, lbl)
        for w in (fr, row, ik, lbl):
            w.bind("<Button-1>", lambda e, k=key: self.go(k))
            w.bind("<Enter>",  lambda e, f=fr, r=row, i=ik, l=lbl: [x.config(bg="#1A3A60") for x in (f,r,i,l)])
            w.bind("<Leave>",  lambda e, k=key: self._reset(k))

    def _reset(self, key):
        active = key == self._page
        bg = C.PRIMARY_D if active else C.BG_DARK
        fg = C.FG_WHITE  if active else C.FG_SIDE
        for w in self._btns[key]: w.config(bg=bg)
        self._btns[key][3].config(fg=fg)

    def _set_active(self, key):
        for k in self._btns: self._reset(k)
        if key in self._btns:
            for w in self._btns[key]: w.config(bg=C.PRIMARY_D)
            self._btns[key][3].config(fg=C.FG_WHITE)

    def go(self, key):
        self._page = key; self._set_active(key)
        for w in self._area.winfo_children(): w.destroy()
        if   key == "dash":         AdminDash(self._area,    self.db).pack(fill="both", expand=True)
        elif key == "courses":      AdminCourses(self._area, self.db).pack(fill="both", expand=True)
        elif key == "videos":       AdminVideos(self._area,  self.db).pack(fill="both", expand=True)
        elif key == "students":     AdminStudents(self._area,self.db).pack(fill="both", expand=True)
        elif key == "reservations": AdminAllRes(self._area,  self.db).pack(fill="both", expand=True)


# ── Admin Dashboard ──────────────────────────────────────────

class AdminDash(tk.Frame):
    def __init__(self, parent, db, **kw):
        super().__init__(parent, bg=C.BG, **kw)
        self.db = db; self._build()

    def _build(self):
        sc = Scroll(self); sc.pack(fill="both", expand=True)
        p  = sc.inner; p.config(padx=32, pady=16)
        sec_header(p, "Admin Dashboard", "System overview & analytics").pack(fill="x", pady=(0, 18))

        s = self.db.stats()

        # KPI tiles
        sr = tk.Frame(p, bg=C.BG); sr.pack(fill="x", pady=(0, 18))
        sr.columnconfigure((0,1,2,3,4), weight=1)
        for i, (lbl, val, ic, col) in enumerate([
            ("Total Students",    str(s["students"]),       "👥", C.PRIMARY),
            ("Total Courses",     str(s["courses"]),        "📚", C.ACCENT),
            ("Active Courses",    str(s["active"]),         "✅", C.SUCCESS),
            ("Total Enrollments", str(s["reservations"]),   "📋", C.WARNING),
            ("Revenue ($)",       f"{s['revenue']:.0f}",   "💰", C.SUCCESS),
        ]):
            stat_tile(sr, lbl, val, ic, col).grid(row=0, column=i, padx=6, sticky="nsew")

        # New this week
        nw_bar = tk.Frame(p, bg=C.BG_CARD,
                           highlightbackground=C.BORDER, highlightthickness=1)
        nw_bar.pack(fill="x", pady=(0, 16))
        nb = tk.Frame(nw_bar, bg=C.BG_CARD); nb.pack(fill="x", padx=16, pady=10)
        tk.Label(nb, text="🆕  New enrollments this week: ",
                 bg=C.BG_CARD, fg=C.FG_MED, font=F.BODY).pack(side="left")
        tk.Label(nb, text=str(s["new_week"]), bg=C.BG_CARD, fg=C.SUCCESS, font=F.H3).pack(side="left")

        # Two-col
        cols = tk.Frame(p, bg=C.BG); cols.pack(fill="both", expand=True)
        lc = tk.Frame(cols, bg=C.BG); lc.pack(side="left", fill="both", expand=True, padx=(0,8))
        rc = tk.Frame(cols, bg=C.BG); rc.pack(side="left", fill="both", expand=True, padx=(8,0))

        # Popular courses
        c1 = tk.Frame(lc, bg=C.BG_CARD,
                       highlightbackground=C.BORDER, highlightthickness=1)
        c1.pack(fill="both", expand=True)
        card_hdr(c1, "🔥 Most Popular Courses")
        for i, c in enumerate(s["popular"]):
            pct = (c["enrolled"] / c["capacity"] * 100) if c["capacity"] else 0
            row = tk.Frame(c1, bg=C.BG_CARD); row.pack(fill="x", padx=16, pady=5)
            tk.Label(row, text=f"{i+1}.", bg=C.BG_CARD, fg=C.FG_LIGHT, font=F.SM, width=2).pack(side="left")
            info = tk.Frame(row, bg=C.BG_CARD); info.pack(side="left", fill="x", expand=True, padx=6)
            tk.Label(info, text=c["title"], bg=C.BG_CARD, fg=C.FG, font=F.SMB).pack(anchor="w")
            bg_bar = tk.Frame(info, bg=C.DIVIDER, height=6); bg_bar.pack(fill="x", pady=2)
            tk.Frame(bg_bar, bg=C.PRIMARY, width=max(4, int(180*pct/100)), height=6).place(x=0,y=0)
            tk.Label(row, text=f"{c['enrolled']}/{c['capacity']}", bg=C.BG_CARD,
                     fg=C.FG_MED, font=F.XS).pack(side="right")
            tk.Frame(c1, bg=C.DIVIDER, height=1).pack(fill="x", padx=16)

        # Category chart
        c2 = tk.Frame(rc, bg=C.BG_CARD,
                       highlightbackground=C.BORDER, highlightthickness=1)
        c2.pack(fill="both", expand=True)
        card_hdr(c2, "📊 Enrollments by Category")
        pal = [C.PRIMARY, C.ACCENT, C.SUCCESS, C.WARNING, C.DANGER, C.INFO, C.PRIMARY_L, C.SUCCESS_L]
        mx  = max((c["cnt"] for c in s["categories"]), default=1) or 1
        for i, cat in enumerate(s["categories"]):
            row = tk.Frame(c2, bg=C.BG_CARD); row.pack(fill="x", padx=16, pady=5)
            cl  = pal[i % len(pal)]
            tk.Label(row, text=cat["category"], bg=C.BG_CARD, fg=C.FG,
                     font=F.SM, width=14, anchor="w").pack(side="left")
            bg_bar = tk.Frame(row, bg=C.DIVIDER, height=14); bg_bar.pack(side="left", fill="x", expand=True, padx=6)
            tk.Frame(bg_bar, bg=cl, width=max(4, int(150*cat["cnt"]/mx)), height=14).place(x=0,y=0)
            tk.Label(row, text=str(cat["cnt"]), bg=C.BG_CARD, fg=C.FG_MED, font=F.XS).pack(side="right")


# ── Admin Courses ─────────────────────────────────────────────

class AdminCourses(tk.Frame):
    def __init__(self, parent, db, **kw):
        super().__init__(parent, bg=C.BG, **kw)
        self.db = db; self._eid = None; self._courses = []
        self._build(); self._load()

    def _build(self):
        top = tk.Frame(self, bg=C.BG, padx=32, pady=16)
        top.pack(fill="x")
        sec_header(top, "Manage Courses", "Add, update, or remove courses").pack(fill="x")

        bar = tk.Frame(self, bg=C.BG_CARD,
                        highlightbackground=C.BORDER, highlightthickness=1)
        bar.pack(fill="x", padx=32, pady=(0, 8))
        bi = tk.Frame(bar, bg=C.BG_CARD); bi.pack(fill="x", padx=12, pady=8)
        Btn(bi, "Add New",       cmd=self._new_form,    preset="primary", icon="➕", small=True).pack(side="left", padx=(0,6))
        Btn(bi, "Edit Selected", cmd=self._edit_sel,    preset="warning", icon="✏",  small=True).pack(side="left", padx=(0,6))
        Btn(bi, "Delete",        cmd=self._delete,      preset="danger",  icon="🗑",  small=True).pack(side="left", padx=(0,6))
        Btn(bi, "Toggle Status", cmd=self._toggle,      preset="ghost",   icon="⊙",  small=True).pack(side="left", padx=(0,6))
        Btn(bi, "Refresh",       cmd=self._load,        preset="ghost",   icon="↺",  small=True).pack(side="left")
        self._cnt = tk.Label(bi, text="", bg=C.BG_CARD, fg=C.FG_LIGHT, font=F.SM)
        self._cnt.pack(side="right")

        # Split layout
        split = tk.Frame(self, bg=C.BG)
        split.pack(fill="both", expand=True, padx=32, pady=(0, 16))

        # Table (left)
        tf = tk.Frame(split, bg=C.BG)
        tf.pack(side="left", fill="both", expand=True, padx=(0, 8))
        cols = [
            {"id":"id",          "label":"ID",        "w":40},
            {"id":"title",       "label":"Title",      "w":180},
            {"id":"instructor",  "label":"Instructor", "w":130},
            {"id":"category",    "label":"Category",   "w":100},
            {"id":"duration",    "label":"Duration",   "w":80},
            {"id":"price",       "label":"Price",      "w":70, "anchor":"e"},
            {"id":"enrolled",    "label":"Enrolled",   "w":65, "anchor":"center"},
            {"id":"cap",         "label":"Cap",        "w":50, "anchor":"center"},
            {"id":"status",      "label":"Status",     "w":70},
        ]
        self._tbl = Table(tf, cols); self._tbl.pack(fill="both", expand=True)
        self._tbl.tv.bind("<<TreeviewSelect>>", self._on_sel)

        # Form (right)
        self._form_fr = tk.Frame(split, bg=C.BG, width=290)
        self._form_fr.pack(side="right", fill="y")
        self._form_fr.pack_propagate(False)
        self._build_form()

    def _build_form(self):
        for w in self._form_fr.winfo_children(): w.destroy()
        fm = tk.Frame(self._form_fr, bg=C.BG_CARD,
                       highlightbackground=C.BORDER, highlightthickness=1)
        fm.pack(fill="both", expand=True)

        hdr = tk.Frame(fm, bg=C.PRIMARY); hdr.pack(fill="x")
        self._ftitle = tk.Label(hdr, text="Add New Course", bg=C.PRIMARY,
                                 fg=C.FG_WHITE, font=F.H4, padx=14, pady=10)
        self._ftitle.pack(anchor="w")

        body = tk.Frame(fm, bg=C.BG_CARD)
        body.pack(fill="both", expand=True, padx=14, pady=10)

        self._ft   = Entry(body, label="Course Title *",   w=25); self._ft.pack(fill="x", pady=3)
        self._fi   = Entry(body, label="Instructor *",      w=25); self._fi.pack(fill="x", pady=3)
        self._fc   = Combo(body, label="Category *",
                           values=["Programming","Web Dev","Data Science","Design",
                                   "Cloud","Security","Mobile","Marketing"], w=23)
        self._fc.pack(fill="x", pady=3)
        self._fd   = Entry(body, label="Duration *",        w=25); self._fd.pack(fill="x", pady=3)
        self._fpr  = Entry(body, label="Price ($) *",       w=25); self._fpr.pack(fill="x", pady=3)
        self._fca  = Entry(body, label="Capacity *",        w=25); self._fca.pack(fill="x", pady=3)
        self._fsc  = Entry(body, label="Schedule",          w=25); self._fsc.pack(fill="x", pady=3)
        self._fde  = Entry(body, label="Description",       w=25); self._fde.pack(fill="x", pady=3)

        br = tk.Frame(body, bg=C.BG_CARD); br.pack(fill="x", pady=8)
        Btn(br, "Save",  cmd=self._save,  preset="success", icon="💾", small=True).pack(side="left", padx=(0,6))
        Btn(br, "Clear", cmd=self._clear, preset="ghost",   icon="✖",  small=True).pack(side="left")

    def _clear(self):
        self._eid = None
        self._ftitle.config(text="Add New Course")
        for e in (self._ft, self._fi, self._fd, self._fpr, self._fca, self._fsc, self._fde):
            e.clear()
        self._fc.set("Programming")

    def _new_form(self):
        self._clear()

    def _load(self):
        self._courses = self.db.get_courses()
        rows = [(c["id"], c["title"], c["instructor"], c["category"],
                 c["duration"], f"${c['price']:.0f}", c["enrolled"],
                 c["capacity"], c["status"].upper())
                for c in self._courses]
        self._tbl.load(rows)
        self._cnt.config(text=f"{len(self._courses)} course(s)")

    def _on_sel(self, _=None):
        vals = self._tbl.selected()
        if not vals: return
        cid = int(vals[0])
        c = next((x for x in self._courses if x["id"] == cid), None)
        if not c: return
        self._eid = cid
        self._ftitle.config(text="Edit Course")
        self._ft.set(c["title"]);         self._fi.set(c["instructor"])
        self._fc.set(c["category"]);      self._fd.set(c["duration"])
        self._fpr.set(str(c["price"]));   self._fca.set(str(c["capacity"]))
        self._fsc.set(c.get("schedule") or "")
        self._fde.set(c.get("description") or "")

    def _edit_sel(self):
        if not self._tbl.selected():
            Toast.show(self.winfo_toplevel(), "Select a course first.", "warning"); return
        self._on_sel()

    def _save(self):
        title = self._ft.get();  inst  = self._fi.get()
        cat   = self._fc.get();  dur   = self._fd.get()
        prs   = self._fpr.get(); caps  = self._fca.get()
        sched = self._fsc.get(); desc  = self._fde.get()
        root  = self.winfo_toplevel()
        if not all([title, inst, cat, dur, prs, caps]):
            Toast.show(root, "Fill in all required fields.", "error"); return
        try:
            price = float(prs); cap = int(caps)
        except ValueError:
            Toast.show(root, "Price must be a number; Capacity must be integer.", "error"); return
        if self._eid:
            ok, msg = self.db.update_course(self._eid, title=title, instructor=inst,
                                             category=cat, duration=dur, price=price,
                                             capacity=cap, schedule=sched, description=desc)
        else:
            ok, msg = self.db.add_course(title, inst, cat, dur, price, cap, desc, sched)
        Toast.show(root, msg, "success" if ok else "error")
        if ok:
            self._clear(); self._load()

    def _delete(self):
        vals = self._tbl.selected()
        if not vals:
            Toast.show(self.winfo_toplevel(), "Select a course first.", "warning"); return
        cid   = int(vals[0]); title = vals[1]
        if not messagebox.askyesno("Delete Course",
                                   f"Delete '{title}'?\n\nThis also removes all enrollments.",
                                   parent=self): return
        ok, msg = self.db.delete_course(cid)
        Toast.show(self.winfo_toplevel(), msg, "success" if ok else "error")
        if ok: self._clear(); self._load()

    def _toggle(self):
        vals = self._tbl.selected()
        if not vals:
            Toast.show(self.winfo_toplevel(), "Select a course first.", "warning"); return
        cid    = int(vals[0])
        status = "active" if vals[8].lower() == "inactive" else "inactive"
        self.db.update_course(cid, status=status)
        Toast.show(self.winfo_toplevel(), f"Status set to {status}.", "success")
        self._load()


# ── Admin Videos ─────────────────────────────────────────────

class AdminVideos(tk.Frame):
    """Admin panel for managing the video library."""

    def __init__(self, parent, db, **kw):
        super().__init__(parent, bg=C.BG, **kw)
        self.db = db
        self._eid = None
        self._videos = []
        self._build()
        self._load()

    def _build(self):
        top = tk.Frame(self, bg=C.BG, padx=32, pady=16)
        top.pack(fill="x")
        sec_header(top, "Manage Videos", "Add, edit or remove videos from the learning library").pack(fill="x")

        # Action bar
        bar = tk.Frame(self, bg=C.BG_CARD,
                        highlightbackground=C.BORDER, highlightthickness=1)
        bar.pack(fill="x", padx=32, pady=(0, 8))
        bi = tk.Frame(bar, bg=C.BG_CARD); bi.pack(fill="x", padx=12, pady=8)
        Btn(bi, "Add New",       cmd=self._new_form,  preset="primary", icon="➕", small=True).pack(side="left", padx=(0,6))
        Btn(bi, "Edit Selected", cmd=self._edit_sel,  preset="warning", icon="✏",  small=True).pack(side="left", padx=(0,6))
        Btn(bi, "Delete",        cmd=self._delete,    preset="danger",  icon="🗑",  small=True).pack(side="left", padx=(0,6))
        Btn(bi, "Preview",       cmd=self._preview,   preset="accent",  icon="▶",  small=True).pack(side="left", padx=(0,6))
        Btn(bi, "Refresh",       cmd=self._load,      preset="ghost",   icon="↺",  small=True).pack(side="left")
        self._cnt = tk.Label(bi, text="", bg=C.BG_CARD, fg=C.FG_LIGHT, font=F.SM)
        self._cnt.pack(side="right")

        # Split: table + form
        split = tk.Frame(self, bg=C.BG)
        split.pack(fill="both", expand=True, padx=32, pady=(0, 16))

        # Table (left side)
        tf = tk.Frame(split, bg=C.BG)
        tf.pack(side="left", fill="both", expand=True, padx=(0, 8))

        cols = [
            {"id":"id",       "label":"ID",          "w":40},
            {"id":"title",    "label":"Title",        "w":220},
            {"id":"category", "label":"Category",     "w":110},
            {"id":"level",    "label":"Level",        "w":90},
            {"id":"duration", "label":"Duration",     "w":90},
            {"id":"url",      "label":"YouTube URL",  "w":280},
        ]
        self._tbl = Table(tf, cols)
        self._tbl.pack(fill="both", expand=True)
        self._tbl.tv.bind("<<TreeviewSelect>>", self._on_sel)

        # Form (right side)
        self._form_fr = tk.Frame(split, bg=C.BG, width=300)
        self._form_fr.pack(side="right", fill="y")
        self._form_fr.pack_propagate(False)
        self._build_form()

    def _build_form(self):
        for w in self._form_fr.winfo_children():
            w.destroy()

        fm = tk.Frame(self._form_fr, bg=C.BG_CARD,
                       highlightbackground=C.BORDER, highlightthickness=1)
        fm.pack(fill="both", expand=True)

        hdr = tk.Frame(fm, bg="#E53935"); hdr.pack(fill="x")
        self._ftitle = tk.Label(hdr, text="Add New Video", bg="#E53935",
                                 fg=C.FG_WHITE, font=F.H4, padx=14, pady=10)
        self._ftitle.pack(anchor="w")

        body = tk.Frame(fm, bg=C.BG_CARD)
        body.pack(fill="both", expand=True, padx=14, pady=10)

        self._fvt  = Entry(body, label="Video Title *",    w=26); self._fvt.pack(fill="x", pady=3)
        self._fvd  = Entry(body, label="Description",      w=26); self._fvd.pack(fill="x", pady=3)
        self._fvu  = Entry(body, label="YouTube URL *",    w=26); self._fvu.pack(fill="x", pady=3)
        self._fvdu = Entry(body, label="Duration (e.g. 2h 30min)", w=26); self._fvdu.pack(fill="x", pady=3)
        self._fvc  = Combo(body, label="Category *",
                           values=["Programming","Web Dev","Data Science","Design",
                                   "Cloud","Security","Mobile","Marketing"], w=24)
        self._fvc.pack(fill="x", pady=3)
        self._fvl  = Combo(body, label="Level *",
                           values=["Beginner","Intermediate","Advanced"], w=24)
        self._fvl.pack(fill="x", pady=3)

        # URL hint
        hint = tk.Frame(body, bg="#FFF8E1",
                         highlightbackground="#FFE082", highlightthickness=1)
        hint.pack(fill="x", pady=6)
        tk.Label(hint, text="💡 Paste the full YouTube URL\ne.g. https://www.youtube.com/watch?v=xxxxx",
                 bg="#FFF8E1", fg="#795548", font=F.XS,
                 justify="left", padx=8, pady=6).pack(anchor="w")

        br = tk.Frame(body, bg=C.BG_CARD); br.pack(fill="x", pady=4)
        Btn(br, "Save",  cmd=self._save,  preset="success", icon="💾", small=True).pack(side="left", padx=(0,6))
        Btn(br, "Clear", cmd=self._clear, preset="ghost",   icon="✖",  small=True).pack(side="left")

    def _clear(self):
        self._eid = None
        self._ftitle.config(text="Add New Video")
        for e in (self._fvt, self._fvd, self._fvu, self._fvdu):
            e.clear()
        self._fvc.set("Programming")
        self._fvl.set("Beginner")

    def _new_form(self):
        self._clear()

    def _load(self):
        self._videos = self.db.get_videos()
        rows = [(v["id"], v["title"], v["category"], v["level"],
                 v.get("duration") or "N/A", v["youtube_url"])
                for v in self._videos]
        self._tbl.load(rows)
        self._cnt.config(text=f"{len(self._videos)} video(s)")

    def _on_sel(self, _=None):
        vals = self._tbl.selected()
        if not vals: return
        vid = int(vals[0])
        v   = next((x for x in self._videos if x["id"] == vid), None)
        if not v: return
        self._eid = vid
        self._ftitle.config(text="Edit Video")
        self._fvt.set(v["title"])
        self._fvd.set(v.get("description") or "")
        self._fvu.set(v["youtube_url"])
        self._fvdu.set(v.get("duration") or "")
        self._fvc.set(v["category"])
        self._fvl.set(v["level"])

    def _edit_sel(self):
        if not self._tbl.selected():
            Toast.show(self.winfo_toplevel(), "Select a video first.", "warning"); return
        self._on_sel()

    def _save(self):
        title = self._fvt.get(); desc  = self._fvd.get()
        url   = self._fvu.get(); dur   = self._fvdu.get()
        cat   = self._fvc.get(); lvl   = self._fvl.get()
        root  = self.winfo_toplevel()

        if not title:
            Toast.show(root, "Video title is required.", "error"); return
        if not url or "youtube" not in url.lower():
            Toast.show(root, "Please enter a valid YouTube URL.", "error"); return

        if self._eid:
            ok, msg = self.db.update_video(self._eid, title=title, description=desc,
                                            youtube_url=url, duration=dur,
                                            category=cat, level=lvl)
        else:
            ok, msg = self.db.add_video(title, desc, url, dur, cat, lvl)

        Toast.show(root, msg, "success" if ok else "error")
        if ok:
            self._clear(); self._load()

    def _delete(self):
        vals = self._tbl.selected()
        if not vals:
            Toast.show(self.winfo_toplevel(), "Select a video first.", "warning"); return
        vid   = int(vals[0])
        title = vals[1]
        if not messagebox.askyesno("Delete Video",
                                   f"Delete video:\n\n  {title}\n\nThis cannot be undone.",
                                   parent=self): return
        ok, msg = self.db.delete_video(vid)
        Toast.show(self.winfo_toplevel(), msg, "success" if ok else "error")
        if ok:
            self._clear(); self._load()

    def _preview(self):
        vals = self._tbl.selected()
        if not vals:
            Toast.show(self.winfo_toplevel(), "Select a video to preview.", "warning"); return
        url   = vals[5]
        title = vals[1]
        try:
            webbrowser.open(url)
            Toast.show(self.winfo_toplevel(), f"Opening: {title[:40]}", "info")
        except Exception as e:
            Toast.show(self.winfo_toplevel(), f"Could not open browser: {e}", "error")


# ── Admin Students ────────────────────────────────────────────

class AdminStudents(tk.Frame):
    def __init__(self, parent, db, **kw):
        super().__init__(parent, bg=C.BG, **kw)
        self.db = db; self._students = []
        self._build(); self._load()

    def _build(self):
        top = tk.Frame(self, bg=C.BG, padx=32, pady=16)
        top.pack(fill="x")
        sec_header(top, "All Students", "View and manage registered students").pack(fill="x")

        bar = tk.Frame(self, bg=C.BG_CARD,
                        highlightbackground=C.BORDER, highlightthickness=1)
        bar.pack(fill="x", padx=32, pady=(0, 8))
        bi = tk.Frame(bar, bg=C.BG_CARD); bi.pack(fill="x", padx=12, pady=8)
        Btn(bi, "Delete Student",    cmd=self._delete,          preset="danger",  icon="🗑",  small=True).pack(side="left", padx=(0,8))
        Btn(bi, "View Enrollments",  cmd=self._view_enrollments,preset="accent",  icon="📋", small=True).pack(side="left", padx=(0,8))
        Btn(bi, "Refresh",           cmd=self._load,            preset="ghost",   icon="↺",  small=True).pack(side="left")
        self._cnt = tk.Label(bi, text="", bg=C.BG_CARD, fg=C.FG_LIGHT, font=F.SM)
        self._cnt.pack(side="right")

        cols = [
            {"id":"id",        "label":"ID",        "w":50},
            {"id":"name",      "label":"Full Name",  "w":180},
            {"id":"username",  "label":"Username",   "w":120},
            {"id":"email",     "label":"Email",      "w":200},
            {"id":"phone",     "label":"Phone",      "w":130},
            {"id":"joined",    "label":"Joined On",  "w":140},
        ]
        fr = tk.Frame(self, bg=C.BG, padx=32, pady=(0,16))
        fr.pack(fill="both", expand=True)
        self._tbl = Table(fr, cols); self._tbl.pack(fill="both", expand=True)

    def _load(self):
        self._students = self.db.get_users()
        rows = [(s["id"], s["full_name"], s["username"], s["email"],
                 s.get("phone") or "N/A", s["created_at"][:16])
                for s in self._students]
        self._tbl.load(rows)
        self._cnt.config(text=f"{len(self._students)} student(s)")

    def _delete(self):
        vals = self._tbl.selected()
        if not vals:
            Toast.show(self.winfo_toplevel(), "Select a student.", "warning"); return
        uid = int(vals[0]); name = vals[1]
        if not messagebox.askyesno("Delete Student",
                                   f"Delete '{name}'?\nAll their reservations will be removed.",
                                   parent=self): return
        ok, msg = self.db.delete_user(uid)
        Toast.show(self.winfo_toplevel(), msg, "success" if ok else "error")
        if ok: self._load()

    def _view_enrollments(self):
        vals = self._tbl.selected()
        if not vals:
            Toast.show(self.winfo_toplevel(), "Select a student.", "warning"); return
        uid = int(vals[0]); name = vals[1]
        res = self.db.my_reservations(uid)

        win = tk.Toplevel(self); win.title(f"Enrollments — {name}")
        win.geometry("700x420"); win.config(bg=C.BG)
        win.grab_set()

        tk.Label(win, text=f"📋  Courses enrolled by {name}",
                 bg=C.BG, fg=C.FG, font=F.H3).pack(pady=(16, 8), padx=16, anchor="w")
        cols = [
            {"id":"title",       "label":"Course",      "w":220},
            {"id":"instructor",  "label":"Instructor",  "w":150},
            {"id":"category",    "label":"Category",    "w":110},
            {"id":"date",        "label":"Reserved On", "w":140},
        ]
        tbl = Table(win, cols); tbl.pack(fill="both", expand=True, padx=16, pady=(0,8))
        rows = [(r["title"], r["instructor"], r["category"], r["reserved_at"][:16])
                for r in res]
        tbl.load(rows)
        if not res:
            tk.Label(win, text="No enrollments found.", bg=C.BG,
                     fg=C.FG_LIGHT, font=F.BODY).pack(pady=10)
        Btn(win, "Close", cmd=win.destroy, preset="ghost", small=True).pack(pady=8)


# ── Admin All Reservations ────────────────────────────────────

class AdminAllRes(tk.Frame):
    def __init__(self, parent, db, **kw):
        super().__init__(parent, bg=C.BG, **kw)
        self.db = db; self._build(); self._load()

    def _build(self):
        top = tk.Frame(self, bg=C.BG, padx=32, pady=16)
        top.pack(fill="x")
        sec_header(top, "All Reservations", "Complete enrollment audit across all courses").pack(fill="x")

        bar = tk.Frame(self, bg=C.BG_CARD,
                        highlightbackground=C.BORDER, highlightthickness=1)
        bar.pack(fill="x", padx=32, pady=(0, 8))
        bi = tk.Frame(bar, bg=C.BG_CARD); bi.pack(fill="x", padx=12, pady=8)
        Btn(bi, "Refresh", cmd=self._load, preset="ghost", icon="↺", small=True).pack(side="left")
        self._cnt = tk.Label(bi, text="", bg=C.BG_CARD, fg=C.FG_LIGHT, font=F.SM)
        self._cnt.pack(side="right")

        cols = [
            {"id":"id",         "label":"ID",          "w":50},
            {"id":"student",    "label":"Student",     "w":160},
            {"id":"email",      "label":"Email",       "w":180},
            {"id":"course",     "label":"Course",      "w":210},
            {"id":"instructor", "label":"Instructor",  "w":130},
            {"id":"category",   "label":"Category",    "w":100},
            {"id":"status",     "label":"Status",      "w":80},
            {"id":"date",       "label":"Reserved On", "w":130},
        ]
        fr = tk.Frame(self, bg=C.BG, padx=32, pady=(0,16))
        fr.pack(fill="both", expand=True)
        self._tbl = Table(fr, cols); self._tbl.pack(fill="both", expand=True)

    def _load(self):
        recs = self.db.all_reservations()
        rows = [(r["id"], r["full_name"], r["email"], r["title"],
                 r["instructor"], r["category"], r["status"].upper(),
                 r["reserved_at"][:16])
                for r in recs]
        self._tbl.load(rows)
        self._cnt.config(text=f"{len(recs)} reservation(s)")


# ══════════════════════════════════════════════════════════════
#  GUEST COURSE BROWSER (no login)
# ══════════════════════════════════════════════════════════════

class GuestBrowser(tk.Frame):
    def __init__(self, parent, db, go_back, go_login, **kw):
        super().__init__(parent, bg=C.BG, **kw)
        self._db = db; self._back = go_back; self._login = go_login

        # Mini nav
        nav = tk.Frame(self, bg=C.PRIMARY_D, height=54)
        nav.pack(fill="x"); nav.pack_propagate(False)
        ni = tk.Frame(nav, bg=C.PRIMARY_D); ni.pack(fill="both", padx=20)
        tk.Label(ni, text="🎓 EduReserve — Course Catalog",
                 bg=C.PRIMARY_D, fg=C.FG_WHITE, font=F.LOGO).pack(side="left", pady=10)
        Btn(ni, "Login to Enroll", cmd=go_login, preset="accent", small=True).pack(side="right", pady=8)
        Btn(ni, "← Back",         cmd=go_back,  preset="ghost",  small=True).pack(side="right", padx=8, pady=8)

        guest = {"id": -1, "full_name": "Guest", "username": "guest", "role": "guest", "email": "", "phone": ""}

        class GuestDB:
            def __init__(self, real): self._r = real
            def get_courses(self, *a, **kw): return self._r.get_courses(*a, **kw)
            def is_enrolled(self, *a, **kw): return False
            def enroll(self, *a, **kw):      return False, "Please login to enroll."

        CourseBrowser(self, guest, GuestDB(db)).pack(fill="both", expand=True)


# ══════════════════════════════════════════════════════════════
#  ROOT APPLICATION
# ══════════════════════════════════════════════════════════════

class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Online Course Reservation System")
        self.geometry("1280x800")
        self.minsize(1024, 680)
        self.configure(bg=C.BG)

        # Center on screen
        self.update_idletasks()
        sw = self.winfo_screenwidth()
        sh = self.winfo_screenheight()
        x  = (sw - 1280) // 2
        y  = (sh - 800)  // 2
        self.geometry(f"1280x800+{x}+{y}")

        self.db   = DB()
        self._user = None
        self._show_landing()

    # ── Clear ──────────────────────────────────────────────────
    def _clear(self):
        for w in self.winfo_children():
            w.destroy()

    # ── Page navigation ────────────────────────────────────────
    def _show_landing(self):
        self._clear(); self._user = None
        LandingPage(self,
                    go_login=self._show_login,
                    go_register=self._show_register,
                    go_courses=self._show_guest_courses,
                    ).pack(fill="both", expand=True)

    def _show_login(self, role_hint="student"):
        self._clear()
        LoginPage(self,
                  on_submit=self._do_login,
                  on_register=self._show_register,
                  on_back=self._show_landing,
                  role_hint=role_hint,
                  ).pack(fill="both", expand=True)

    def _show_register(self):
        self._clear()
        RegisterPage(self,
                     on_submit=self._do_register,
                     on_login=self._show_login,
                     on_back=self._show_landing,
                     ).pack(fill="both", expand=True)

    def _show_guest_courses(self):
        self._clear()
        GuestBrowser(self, self.db,
                     go_back=self._show_landing,
                     go_login=self._show_login,
                     ).pack(fill="both", expand=True)

    def _show_student(self):
        self._clear()
        StudentShell(self, self._user, self.db,
                     on_logout=self._logout,
                     ).pack(fill="both", expand=True)

    def _show_admin(self):
        self._clear()
        AdminShell(self, self._user, self.db,
                   on_logout=self._logout,
                   ).pack(fill="both", expand=True)

    # ── Auth ───────────────────────────────────────────────────
    def _do_login(self, username, password):
        user = self.db.login(username, password)
        if user:
            self._user = user
            Toast.show(self, f"Welcome, {user['full_name']}!", "success")
            if user["role"] == "admin":
                self._show_admin()
            else:
                self._show_student()
        else:
            Toast.show(self, "Invalid username or password.", "error")

    def _do_register(self, full_name, email, username, password, phone):
        ok, msg = self.db.register(full_name, email, username, password, phone)
        if ok:
            Toast.show(self, "Account created! Please sign in.", "success")
            self._show_login()
        else:
            Toast.show(self, msg, "error")

    def _logout(self):
        if messagebox.askyesno("Logout", "Are you sure you want to logout?"):
            self._user = None
            self._show_landing()


# ══════════════════════════════════════════════════════════════
#  ENTRY POINT
# ══════════════════════════════════════════════════════════════

if __name__ == "__main__":
    app = App()
    app.mainloop()
