# How to Host Your Website Publicly

Since you are using a **SQLite database** (a file-based database), the best and easiest free hosting option is **PythonAnywhere**. It supports persistent files (like your database and uploaded images) much better than other free tiers like Render or Vercel (which delete files when the server restarts).

## Option 1: PythonAnywhere (Recommended)

This service is perfect for Flask + SQLite apps.

### Prerequisites
1. **Sign Up**: Create a free account at [https://www.pythonanywhere.com/](https://www.pythonanywhere.com/).
2. **Verify Email**: Verify your email address to enable internet access for installing packages.

### Step 1: Upload Your Code
1. Go to the **Dashboard** -> **Files** tab.
2. You can upload your files (`app.py`, `requirements.txt`, `traveltalk.db`) and folders (`templates/`, `static/`) manually using the "Upload a file" button.
   - *Tip: It's faster to zip your project folder on your computer, upload the zip file, and then unzip it.*
3. To unzip: Open a **Bash** console from the Dashboard, and run:
   ```bash
   unzip your_project.zip
   ```

### Step 2: Install Dependencies
1. Open a **Bash** console (Dashboard -> Consoles).
2. Run the following command to install Flask and other libraries:
   ```bash
   pip3 install -r requirements.txt --user
   ```

### Step 3: Configure the Web App
1. Go to the **Web** tab.
2. Click **"Add a new web app"**.
3. Choose **"Next"** -> **"Flask"** -> **"Python 3.10"** (or your preferred version).
4. **Path to your app code**: It usually defaults to `/home/yourusername/mysite/flask_app.py`. **Change this path** to where you uploaded your `app.py`.
   - Example: `/home/yourusername/traveltalk/app.py`
   - *Note: If you are unsure, just accept the default and edit it later.*

### Step 4: Edit the WSGI Configuration File
1. On the **Web** tab, look for the "Code" section.
2. Click the link next to **"WSGI configuration file"** (e.g., `/var/www/yourusername_pythonanywhere_com_wsgi.py`).
3. Delete everything in that file and replace it with this:
   ```python
   import sys
   import os

   # Add your project directory to the sys.path
   project_home = '/home/yourusername/traveltalk'  # <-- UPDATE THIS WITH YOUR USERNAME
   if project_home not in sys.path:
       sys.path = [project_home] + sys.path

   # Import flask app but need to call it "application" for WSGI to work
   from app import app as application
   ```
4. **Save** the file.

### Step 5: Reload
1. Go back to the **Web** tab.
2. Click the big green **"Reload"** button.
3. Click the link to your site (e.g., `http://yourusername.pythonanywhere.com`) to verify it works!

---

## Option 2: Render (Alternative)

Render is great, but **WARNING**: The free tier does not keep your database files. If you restart the server (which happens automatically), **your database will reset and you will lose all new users and posts**. You need a paid "Disk" to keep data, or switch to PostgreSQL (which requires code changes).

If you still want to try it for a demo:

1. Push your code to **GitHub**.
2. Create a new account on [Render.com](https://render.com/).
3. Click **"New +"** -> **"Web Service"**.
4. Connect your GitHub repository.
5. Settings:
   - **Runtime**: Python 3
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `gunicorn app:app` (We created a Procfile for this, so it might auto-detect).
6. Click **"Create Web Service"**.

## Summary
- use **PythonAnywhere** if you want your database to work properly for free.
- use **Render** only if you plan to upgrade to a real database (PostgreSQL) later.
