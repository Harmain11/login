# login

A Flask-based web application for managing advertisements with integrated OpenAI GPT-4 vision-powered image analysis to extract structured ad details.

## Overview

This project provides a web platform to submit, display, edit, and manage advertisements. Users can upload images of advertisements, which are then analyzed using OpenAI's GPT-4 vision model to extract structured information automatically. The application includes database models for ads, images, users, and ChatGPT responses, along with functionalities for admin approval workflows and user authentication.

## Features

- Secure user login with role-based access (admin, user)
- Image upload functionality supporting common formats (PNG, JPG, JPEG, GIF)
- Extraction of advertisement details from images using GPT-4 vision API
- Storage of ads, images, users, and ChatGPT responses in SQLite database
- Admin dashboard for managing and approving/rejecting submitted ads
- Ad submission form with support for multiple locations and keywords
- Editing and deleting ads with image update support
- Responsive UI with drag-and-drop image upload and preview
- Filtering and search capabilities in admin view

## Tech Stack

- Python 3.x
- Flask (web framework)
- Flask-SQLAlchemy (ORM for SQLite database)
- SQLite (database)
- OpenAI API (GPT-4 Turbo model with vision features)
- HTML/CSS/JavaScript (frontend)
- Bootstrap (for login page styling)

## Folder Structure

- `app.py`: Core Flask application defining routes, database models, and OpenAI integration.
- `user.py`: Contains Flask routes and logic focused on user interactions, ad submission, and ChatGPT API calls.
- `database_schema0204-2.sql`: SQL script defining the relational schema for ads, businesses, users, images, and related entities.
- `static/styles.css`: CSS styles for the application UI including forms, tables, buttons, and upload box.
- `templates/`:
  - `index.html`: Login page template.
  - `user.html`: Main user interface for ad submission, image upload, and displaying ChatGPT responses.
  - `admin_dashboard.html`: Admin interface to view, filter, approve, and reject ads.
  - `edit.html`: Form template for updating ad details and images.

## Setup

1. Clone the repository:
   ```bash
   git clone <repository_url>
   cd login
   ```

2. Create and activate a Python virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
   (Note: Create `requirements.txt` including `flask`, `flask_sqlalchemy`, `openai`, `werkzeug`, etc.)

4. Set environment variables for secret keys and OpenAI API key:
   ```bash
   export FLASK_APP=app.py
   export FLASK_ENV=development
   export OPENAI_REDACTED_SECRET_ASSIGNMENT =REDACTED_SECRET
   export SECRET_KEY=REDACTED_SECRET
   ```

5. Initialize the database (SQLite):
   ```bash
   flask shell
   >>> from app import db
   >>> db.create_all()
   >>> exit()
   ```

6. Ensure the upload folder exists:
   ```bash
   mkdir -p static/uploads
   ```

7. Run the application:
   ```bash
   flask run
   ```

## Usage

- Navigate to the login page (`/`) to sign in with a username, password, and role.
- After login, users can upload ad images and submit associated advertisement details.
- Uploaded images are processed via the OpenAI GPT-4 Vision API to extract structured ad data automatically.
- Ads are saved in the database and displayed on the user dashboard.
- Admin users access the admin dashboard to review, search, approve, or reject pending ads.
- Users can edit or delete their ads, update images, and provide feedback on ChatGPT responses.
- All image uploads are stored in the `static/uploads` directory.

## Status

This project is under active development.