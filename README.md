# 🏙️ CivicFix – Local Problem Reporting System

**Making our communities better, one report at a time.**

CivicFix is a community-driven civic issue reporting and management platform designed to help citizens report local problems and track their progress. Initially focused on Meerut, Uttar Pradesh, it aims to make civic problem reporting more organized, accessible, and transparent.

## ✨ Features

### 👤 Citizen
- Register and securely log in.
- Report civic issues with descriptions, categories, locations, and photos.
- View submitted complaints.
- Track complaint status.
- Edit or delete pending complaints.

### 🛡️ Admin
- Access a centralized complaint dashboard.
- View and manage all reported issues.
- Update complaint statuses.
- Search and filter complaints.
- Monitor overall complaint statistics.

## 🛠️ Tech Stack

| Technology | Purpose |
|---|---|
| Python Flask | Backend |
| MySQL | Database |
| HTML5 & CSS3 | Frontend |
| JavaScript | Interactivity |
| Bootstrap 5 | Responsive UI |
| Werkzeug | Password hashing |

## 📂 Project Structure

```text
CivicFix/
├── app.py
├── schema.sql
├── requirements.txt
├── .env.example
├── README.md
├── templates/
│   ├── base.html
│   ├── index.html
│   ├── login.html
│   ├── register.html
│   ├── dashboard.html
│   ├── admin.html
│   ├── complaint_form.html
│   ├── complaint_detail.html
│   └── error.html
└── static/
    ├── css/
    │   └── style.css
    └── uploads/
```

## 🚀 Getting Started

### 1. Clone the repository

```bash
git clone https://github.com/mayank5-cmd/CivicFix.git
cd CivicFix
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate it:

**Windows**
```bash
venv\Scripts\activate
```

**Linux/macOS**
```bash
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure MySQL

Create the database using the provided SQL file:

```bash
mysql -u root -p < schema.sql
```

Configure your database credentials using the environment variables described in `.env.example`.

### 5. Run the application

```bash
python app.py
```

Open your browser at:

```text
http://127.0.0.1:5000
```

## 📌 Complaint Statuses

- 🟡 **Pending** – Newly submitted complaint.
- 🔵 **In Progress** – Complaint is being addressed.
- 🟢 **Resolved** – Issue has been resolved.
- 🔴 **Rejected** – Complaint has been rejected.

## 🔮 Future Enhancements

- Interactive map-based complaint locations.
- Email and SMS notifications.
- Complaint analytics and visual dashboards.
- Department-wise complaint assignment.
- Mobile-friendly Progressive Web App.

## 🤝 Contributing

Contributions, suggestions, and improvements are welcome!

1. Fork the repository.
2. Create a feature branch.
3. Commit your changes.
4. Submit a pull request.

## ⚠️ Disclaimer

CivicFix is an independent community initiative and is not an official government platform. Submitting a complaint does not automatically notify municipal authorities or guarantee resolution.

## 👨‍💻 Developer

**Mayank Jaglan**

GitHub: [@mayank5-cmd](https://github.com/mayank5-cmd)

---

⭐ If you find CivicFix useful, consider giving this repository a star!

**CivicFix — Report. Track. Improve.**