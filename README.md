# Chemical Equipment Parameter Visualizer

## 📌 Project Overview
Chemical Equipment Parameter Visualizer is a hybrid Web + Desktop application designed for analyzing and visualizing chemical equipment data. It allows users to upload CSV datasets and view interactive analytics on both web and desktop interfaces.

## ⚙️ Tech Stack
- **Backend**: Django + Django REST Framework (DRF)
- **Web Frontend**: React + Chart.js
- **Desktop App**: PyQt5 + Matplotlib
- **Database**: SQLite

## 🚀 How to Run

### 1. Backend (Django)
```bash
cd backend
python -m venv venv
# Activate venv (Windows: venv\Scripts\activate, Mac/Linux: source venv/bin/activate)
pip install -r ../requirements.txt
python manage.py migrate
python manage.py runserver
```

### 2. Web Frontend (React)
```bash
cd frontend-web
npm install
npm run dev
```

### 3. Desktop App (PyQt5)
```bash
cd desktop-app
python main.py
```

## 📂 Features
- **Data Upload**: Upload CSV files containing equipment parameters (Flowrate, Pressure, Temperature).
- **Dashboard**: View key statistics and charts.
- **Hybrid Access**: Access data via Web Browser or Desktop Application.
- **Reporting**: Generate PDF reports (Backend feature).
