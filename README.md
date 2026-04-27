# MyGym Dashboard - Phase 1

A Python desktop application for gym management.

## Features
- Secure login with role-based access (Owner & Location Manager)
- Centralized dashboard with KPI cards and charts
- Sales and KPI tracking (leads, new members, conversion rate, referrals)
- SQLite local database (no internet required)

## Setup

### Run directly
```bash
pip install -r requirements.txt
python main.py
```

### Build executable (.exe)
```bash
pip install pyinstaller
pyinstaller --onefile --windowed --name MyGym main.py
```
The executable will be in the `dist/` folder.

## Demo Credentials
| Role | Username | Password |
|------|----------|----------|
| Owner (global) | owner | owner123 |
| Manager - Local 1 | manager_local1 | manager123 |
| Manager - Local 2 | manager_local2 | manager123 |
| Manager - Local 3 | manager_local3 | manager123 |

## Project Structure
```
mygym_project/
  main.py           - Entry point
  database.py       - SQLite database + seed data
  styles.py         - UI theme and colors
  login_window.py   - Login screen
  main_window.py    - Main app window + sidebar
  dashboard_page.py - Dashboard module
  sales_page.py     - Sales and KPI module
  components.py     - Reusable UI components
  requirements.txt
```
