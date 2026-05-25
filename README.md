# Academic Management System (Web Application)

A professional **Flask web application** for college academic management, built with **Python**, **MySQL**, **HTML**, **CSS**, **Bootstrap 5**, and **JavaScript**. Features a modern responsive UI with dashboard analytics, multi-subject grading, report cards, and full CRUD operations.

![Python](https://img.shields.io/badge/Python-3.8+-blue)
![Flask](https://img.shields.io/badge/Flask-3.0-green)
![MySQL](https://img.shields.io/badge/MySQL-8.0-orange)
![Bootstrap](https://img.shields.io/badge/Bootstrap-5.3-purple)

---

## Project Overview

This web application converts the terminal-based Academic Management System into a full **browser-based portal** with:

- Admin login with session management
- Interactive dashboard with statistics cards
- Student CRUD with forms and validation
- Live GPA/grade preview on forms
- Search, filter, sort, and pagination
- Printable report cards
- Academic reports page
- Flash messages for all operations

**Admin login:** `admin` / `admin123`

---

## Features

### Web Pages
| Page | Description |
|------|-------------|
| Login | Secure admin authentication |
| Dashboard | Stats cards, top scorer, department analytics |
| View Students | Searchable table with filters & pagination |
| Add Student | Form with subject marks & live preview |
| Update Student | Edit existing records |
| Student Details | Full academic profile |
| Report Card | Printable report with grades & attendance |
| Reports | Top students, failed list, department links |

### Academic Features
- 5 subject marks (Math, Physics, Chemistry, English, CS)
- Auto-calculated total, average, %, GPA, grade
- Semester, section, academic year
- Attendance status (Good / Warning / Critical)
- Pass/Fail performance status

### UI Features
- Sidebar navigation + top navbar
- Bootstrap 5 responsive design
- Statistics cards on dashboard
- Professional data tables
- Form validation (client + server)
- Flash alerts (success, error, warning)
- Mobile-friendly sidebar toggle

---

## Technologies Used

| Technology | Purpose |
|------------|---------|
| Python 3 | Backend logic |
| Flask 3 | Web framework |
| MySQL 8 | Database |
| mysql-connector-python | DB connectivity |
| HTML5 / Jinja2 | Templates |
| CSS3 | Custom styling |
| Bootstrap 5 | UI framework |
| JavaScript | Form preview, validation, UX |

---

## Project Structure

```
academic-management-system/
│
├── app.py                 # Flask routes & application entry
├── services.py            # Web-friendly database service layer
├── database.py            # MySQL connection config
├── utils.py               # GPA, grades, validation logic
├── operations.py          # Original CRUD (CLI - still available)
├── analytics.py           # CLI analytics module
├── reports.py             # CLI reports module
├── exports.py             # CLI CSV exports
├── main.py                # CLI terminal app (optional)
├── schema.sql             # MySQL database schema
├── seed_data.py           # Auto-generate 50-70 sample students
├── sample_data.sql        # Generated SQL inserts (after seeding)
├── requirements.txt
├── README.md
│
├── templates/
│   ├── base.html          # Layout with sidebar & navbar
│   ├── login.html
│   ├── dashboard.html
│   ├── macros.html        # Grade/attendance badges
│   ├── report_card.html
│   ├── reports.html
│   └── students/
│       ├── list.html      # View students
│       ├── form.html      # Add / Update student
│       └── detail.html    # Student profile
│
└── static/
    ├── css/style.css      # Custom professional styles
    └── js/main.js         # GPA preview, validation, alerts
```

---

## Installation

### Prerequisites
- Python 3.8+
- MySQL Server 8.0+
- pip

### Step 1: Clone / Open Project

```bash
cd "project 3"
```

### Step 2: Virtual Environment (Recommended)

```bash
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # macOS/Linux
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Database Setup

```bash
mysql -u root -p < schema.sql
python seed_data.py
```

The seed script inserts **60 realistic students** with Indian names across **CSE, ECE, EEE, MECH, CIVIL, IT** departments—including toppers, average students, failed students, and low-attendance cases.

### Step 5: Configure MySQL Password

Edit `database.py`:

```python
DB_CONFIG = {
    "password": "your_mysql_password",
    ...
}
```

---

## How to Run (Web Application)

```bash
python app.py
```

Open browser: **http://127.0.0.1:5000**

1. Login with `admin` / `admin123`
2. Explore dashboard and student pages

### Run CLI Version (Optional)

```bash
python main.py
```

---

## Sample Screenshots

> Add screenshots after running the web app locally.

| Screenshot | File | Description |
|------------|------|-------------|
| Login | `screenshots/login.png` | Admin login page |
| Dashboard | `screenshots/dashboard.png` | Statistics cards & top scorer |
| Students | `screenshots/students.png` | Student list with filters |
| Add Form | `screenshots/add_student.png` | Add student with GPA preview |
| Report Card | `screenshots/report_card.png` | Printable report card |
| Reports | `screenshots/reports.png` | Reports overview page |

---

## Default Credentials

| Type | Username | Password |
|------|----------|----------|
| **Web Admin** | admin | admin123 |
| **MySQL** | root | (set in database.py) |

> Do not commit real passwords to public GitHub repos.

---

## API Routes

| Route | Method | Description |
|-------|--------|-------------|
| `/` | GET | Redirect to login/dashboard |
| `/login` | GET, POST | Admin login |
| `/logout` | GET | Logout |
| `/dashboard` | GET | Dashboard statistics |
| `/students` | GET | List with search/filter/sort |
| `/students/add` | GET, POST | Add student |
| `/students/<id>` | GET | Student details |
| `/students/<id>/edit` | GET, POST | Update student |
| `/students/<id>/delete` | POST | Delete student |
| `/students/<id>/report-card` | GET | Report card |
| `/reports` | GET | Reports page |

---

## Grade & GPA Rules

| Grade | Percentage |
|-------|------------|
| A+ | ≥ 90% |
| A | ≥ 80% |
| B | ≥ 70% |
| C | ≥ 60% |
| Fail | < 60% |

**GPA** = Percentage ÷ 10

---

## Resume Content

### Short Description

> Built a Flask-based Academic Management web application with MySQL, featuring responsive Bootstrap UI, multi-subject grading with auto GPA calculation, dashboard analytics, report cards, search/filter pagination, and modular Python architecture.

### Resume Bullet Points

- Developed a **Flask** web application with **Bootstrap 5** frontend for academic management including dashboard analytics, CRUD operations, report cards, and session-based admin authentication.
- Implemented **services layer** reusing existing **MySQL** backend with multi-subject marks, automatic GPA/grade calculation, attendance analytics, and flash-message-driven UX.
- Built responsive UI with **sidebar navigation**, statistics cards, searchable/filterable student tables, pagination, and live JavaScript GPA preview on forms.
- Delivered **report card** and **reports** pages with department performance insights, top/failed student analysis, and printable academic summaries.

### Skills

Python · Flask · MySQL · HTML · CSS · Bootstrap · JavaScript · Jinja2 · CRUD · Session Auth · Responsive Web Design

---

## Sample Data (Seed Script)

Populate the database with realistic college data:

```bash
python seed_data.py              # Default: 60 students
python seed_data.py --count 65   # Custom count (50-70)
python seed_data.py --sql-only   # Generate sample_data.sql only
python seed_data.py --keep       # Append without clearing existing
```

**Each record includes:**
- Indian names, unique IDs (`STU0001`–`STU0060`)
- Departments: CSE, ECE, EEE, MECH, CIVIL, IT
- Semester (1–8), section (A–D), phone, email
- 5 subject marks with auto-calculated total, %, GPA, grade
- Attendance % with Good / Warning / Critical status

**Performance mix:** toppers, average, below-average, failed, low-attendance students.

---

## Troubleshooting

| Issue | Solution |
|-------|----------|
| Database connection failed | Start MySQL, check `database.py` password |
| Login not working | Use `admin` / `admin123` (not MySQL password) |
| Empty dashboard | Run `schema.sql` to insert sample data |
| Port in use | Change port in `app.py`: `app.run(port=5001)` |

---

## License

Open source for learning, internships, and portfolio use.
