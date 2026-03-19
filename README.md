# Django Online Voting System with Email OTP

## Project Description
CivicPulse is a secure voting platform built with Django and SQLite. Users must verify their email using OTP before login and voting. Each verified user can vote once.

## Features
- Custom user model with verification and vote status
- OTP generation, expiry, cooldown, and rate limiting
- AJAX signup and OTP verification
- One-vote-per-user enforcement in backend and DB constraint
- Dashboard, voting page, and results chart (Chart.js)

## Tech Stack
- Django
- SQLite
- HTML, CSS, JavaScript
- SMTP Email

## Quick Start
1. Create virtual environment
2. Install requirements
3. Configure environment variables
4. Run migrations
5. Seed candidates
6. Run server

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
python manage.py migrate
python manage.py seed_candidates
python manage.py runserver
```

## SMTP Setup
Set EMAIL_HOST, EMAIL_PORT, EMAIL_HOST_USER, EMAIL_HOST_PASSWORD and DEFAULT_FROM_EMAIL in .env.

## OTP Flow
- Signup creates unverified user
- OTP saved with expiry and sent to email
- Verify endpoint validates OTP and activates account
- Resend endpoint enforces cooldown and request limits

## Main Routes
- /
- /signup/
- /verify-otp/
- /login/
- /dashboard/
- /vote/
- /results/

## Folder Structure
- accounts/
- voting/
- voting_system/
- templates/
- static/

## Future Improvements
- Voting deadlines
- Email confirmation after vote
- Admin analytics
- Background email queue
