
# NGO-CMS

NGO-CMS is a Django-based Content Management System developed for a non-governmental organization (NGO).

## Project Information

- Framework: Django
- Programming Language: Python
- Frontend: HTML, CSS, Bootstrap
- Database: MySQL
- API: Django REST Framework
- Payment Integration: PayPal Sandbox

## Features

- User registration and email verification
- Login and password reset
- Role-based dashboards for Admin, Volunteer and Donor
- Project management
- Blog management
- Media gallery
- Volunteer registration
- Contact form
- One-time and monthly donations
- Donation history
- REST API endpoints

## Hosted Website

https://kaverigadhari645.helioho.st

## Installation

1. Clone the repository:

   ```bash
   git clone https://github.com/AKAUNOX/NGO-CMS.git
   ```

2. Open the project folder:

   ```bash
   cd NGO-CMS
   ```

3. Create a virtual environment:

   ```bash
   python -m venv venv
   ```

4. Activate it on Windows:

   ```bash
   venv\Scripts\activate
   ```

5. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

6. Create your `.env` file using `.env.example` as a reference and enter your own configuration values.

7. Apply database migrations:

   ```bash
   python manage.py migrate
   ```

8. Start the development server:

   ```bash
   python manage.py runserver
   ```

Open http://127.0.0.1:8000/ in your browser.

## Security

- Never upload your actual `.env` file.
- Keep database, email and PayPal credentials private.
- PayPal integration is configured for sandbox testing by default.

## Developer

Developed as an academic project.
