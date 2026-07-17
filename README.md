# Premium Fintech Currency Converter Application

A production-quality, responsive currency exchange web application styled like Revolut, Wise, and Stripe. Built with Python 3.12+, Django 5+, PostgreSQL, Django REST Framework, Bootstrap 5, Chart.js, GSAP, and Font Awesome.

## Main Features

- **Live Currency Converter**: Real-time conversions supporting 160+ world currencies, flag dropdowns, swap button animations, and automatic recalculations.
- **Popular Exchange Rates Card Grid**: Fast, one-click card loading to convert common pairs like USD-NPR, EUR-USD, INR-NPR, and JPY-USD.
- **Dynamic Interactive Trend Charts**: Interactive historical trend visualization using Chart.js, supporting ranges: 7 Days, 30 Days, 90 Days, 1 Year, and 5 Years.
- **Favorites Management**: Save favorite currency pairs for instant conversion access directly on the dashboard.
- **Real-Time Dynamic Currency Details**: Slides open when clicking a currency to show country jurisdiction, symbols, central bank details, and interesting financial facts.
- **Real-Time 60-Second Auto Update**: Automatically updates rates and values in the background, displaying a "Updated just now" live counter.
- **Sleek Dark Mode & Light Mode**: Harmonious color palettes styled with backdrop blurs (glassmorphism), floating mesh gradients, and instant preference caching.
- **Audit Logs & Live Cache Management**: A specialized custom Django Admin panel with automated rate cache operations, API request logs, and conversion history analytics.
- **Robust Security**: Protection against CSRF attacks, request validation, robust error catchers, and database rate caching to prevent external API spam.

---

## Technical Stack & Architecture

- **Backend**: Python 3.12+ & Django 5.x.
- **Database**: PostgreSQL (cached rates, logs, favorites, history).
- **APIs**:
  - Live rates: ExchangeRate-API (via `open.er-api.com` requiring no API key).
  - History: Frankfurter API (for major currencies) with an automatic deterministic random-walk fallback for minor currencies to ensure beautiful charts are always loaded.
- **Frontend**: HTML5, CSS3 (Vanilla custom variables), Bootstrap 5, Vanilla JavaScript, Chart.js, GSAP animations, and Font Awesome.

---

## Installation & Getting Started

### 1. Prerequisites
Ensure you have the following installed:
- Python 3.12+
- PostgreSQL 18+ (running on port `5432` with password `1234` for user `postgres`, or adjust settings in `.env`)

### 2. Quick Start
1. Navigate to the project root directory:
   ```bash
   cd C:\Users\prasa\.gemini\antigravity\scratch\currency_converter
   ```
2. Activate the virtual environment:
   - On Windows (PowerShell):
     ```powershell
     .\.venv\Scripts\Activate.ps1
     ```
   - On Windows (CMD):
     ```cmd
     .\.venv\Scripts\activate.bat
     ```
3. Run the development server:
   ```bash
   python manage.py runserver
   ```
4. Open your browser and navigate to:
   - **Dashboard**: [http://127.0.0.1:8000/](http://127.0.0.1:8000/)
   - **Admin Panel**: [http://127.0.0.1:8000/admin/](http://127.0.0.1:8000/admin/)

---

## Pre-loaded User Credentials

- **Admin Superuser**:
  - **Username**: `admin`
  - **Password**: `admin123`
  - **Permissions**: Can view API logs, refresh cached rates, delete entries, and see conversion analytics.
- **Standard User**:
  - Feel free to click "Get Started" on the homepage and register any local user account to try out the dynamic "Favorites" and "Recent Conversions Log" features!
