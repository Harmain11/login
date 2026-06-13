from flask import Flask, render_template, request, redirect, url_for, flash, session, jsonify
from flask_sqlalchemy import SQLAlchemy
from werkzeug.utils import secure_filename
import os
from datetime import datetime
import base64
import csv
import json
import openai
import re

app = Flask(__name__)
app.secret_key =REDACTED_SECRET
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///ads.db'
# Upload folder is set relative to the "static" folder.
app.config['UPLOAD_FOLDER'] = os.path.join(app.root_path, 'static', 'uploads')
app.config['ALLOWED_EXTENSIONS'] = {'png', 'jpg', 'jpeg', 'gif'}

db = SQLAlchemy(app)

# --------------------
# Database Models
# --------------------
class Ad(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=False)
    company_name = db.Column(db.String(100))
    phone = db.Column(db.String(20))
    email = db.Column(db.String(100))
    industry = db.Column(db.String(100))
    price = db.Column(db.String(20))
    keywords = db.Column(db.String(200))
    locations = db.Column(db.String(200))
    images = db.relationship('Image', backref='ad', lazy=True)

class Image(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    # file_path now stores the relative path (e.g. "uploads/filename.jpg")
    file_path = db.Column(db.String(200))
    file_type = db.Column(db.String(20), nullable=True)
    date_taken = db.Column(db.DateTime, nullable=True)
    geo_data = db.Column(db.String(255), nullable=True)
    ad_id = db.Column(db.Integer, db.ForeignKey('ad.id'), nullable=False)

class ChatGPTResponse(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    response_text = db.Column(db.Text, nullable=False)
    feedback = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

# --------------------
# Helper Functions
# --------------------
def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in app.config['ALLOWED_EXTENSIONS']

def authenticate_user(username, password, role):
    # Ensure the "users.csv" file exists and is properly formatted.
    with open("users.csv", mode="r") as file:
        reader = csv.DictReader(file)
        for row in reader:
            if row["username"] == username and row["password"] =REDACTED_SECRET
                return True
    return False

def add_user(username, password, role):
    with open("users.csv", mode="a", newline="") as file:
        writer = csv.writer(file)
        writer.writerow([username, password, role])

def delete_user(username):
    users = []
    with open("users.csv", mode="r") as file:
        reader = csv.reader(file)
        users = list(reader)

    with open("users.csv", mode="w", newline="") as file:
        writer = csv.writer(file)
        for row in users:
            if row[0] != username:
                writer.writerow(row)

# --------------------
# ChatGPT Integration
# --------------------
# (For security, consider loading the API key from an environment variable.)
openai.REDACTED_SECRET_ASSIGNMENT =REDACTED_SECRET

import os
import json
import re
import base64
import openai

def get_chatgpt_response_from_data(file_data):
    """
    Save the image temporarily, convert it to Base64, and send it to GPT-4 Vision for structured ad extraction.
    """
    try:
        # Define filename and path
        filename = "temp_image.jpg"
        temp_path = os.path.join("uploads", filename)  # Ensure UPLOAD_FOLDER exists
        
        # Save the image locally
        with open(temp_path, "wb") as f:
            f.write(file_data)

        # Convert image to Base64
        base64_image = base64.b64encode(file_data).decode("utf-8")
        image_url = f"data:image/jpeg;base64,{base64_image}"

        # Define prompt messages
        messages = [
            {"role": "system", "content": "You are an assistant that extracts structured advertisement details from images."},
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": "Extract ad details from this image."},
                    {"type": "image_url", "image_url": {"url": image_url}},
                    {"type": "text", "text": (
                        "Return the response in JSON format:\n"
                        "{\n"
                        '  "title": "Ad Title",\n'
                        '  "description": "Ad Description",\n'
                        '  "company": "Company Name",\n'
                        '  "phone": "Phone Number",\n'
                        '  "locations": ["Location1", "Location2"],\n'
                        '  "keywords": ["Keyword1", "Keyword2", "Keyword3"],\n'
                        '  "price": "Price",\n'
                        '  "email": "Company Email",\n'
                        '  "owners": "Owners of the business",\n'
                        '  "service_lane": "Service lane location",\n'
                        '  "instagram": "Instagram profile link"\n'
                        "}"
                    )}
                ]
            }
        ]

        # Call OpenAI API (ensure API key is set in environment variables)
        completion = openai.ChatCompletion.create(
            model="gpt-4-turbo",  # Ensure you have access to vision models
            messages=messages
        )

        # Extract response
        response_text = completion.choices[0].message['content']

        # Clean and parse JSON response
        cleaned_response = re.sub(r'```json\n|\n```', '', response_text).strip()
        try:
            response_data = json.loads(cleaned_response)
        except json.JSONDecodeError:
            response_data = {"error": "Failed to parse ChatGPT response", "details": cleaned_response}

        return response_data

    except Exception as e:
        return {"error": "Error retrieving ChatGPT response", "details": str(e)}





# --------------------
# Routes
# --------------------
@app.route("/")
def index():
    return render_template("index.html")

@app.route("/login", methods=["POST"])
def login():
    username = request.form["username"]
    password =REDACTED_SECRET
    role = request.form["role"]

    if authenticate_user(username, password, role):
        session["username"] = username
        session["role"] = role
        flash("Login successful!", "success")
        if role == "admin":
            return redirect(url_for("admin_dashboard"))
        else:
            return redirect(url_for("user_dashboard"))
    else:
        flash("Invalid credentials!", "danger")
        return redirect(url_for("index"))

@app.route("/admin_dashboard")
def admin_dashboard():
    if "username" in session and session.get("role") == "admin":
        return render_template("admin_dashboard.html")
    flash("Access Denied!", "danger")
    return redirect(url_for("index"))

@app.route("/user_dashboard")
def user_dashboard():
    if "username" in session and session.get("role") == "user":
        ads = Ad.query.all()
        return render_template("user.html", ads=ads)
    flash("Access Denied!", "danger")
    return redirect(url_for("index"))

@app.route("/logout")
def logout():
    session.clear()
    flash("Logged out!", "success")
    return redirect(url_for("index"))

@app.route("/submit_ad", methods=["GET", "POST"])
def submit_ad():
    if "username" not in session or session.get("role") != "user":
        flash("Login required!", "danger")
        return redirect(url_for("index"))

    if request.method == "POST":
        # ----- AJAX branch: Handle image upload and ChatGPT processing -----
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            file = request.files.get('file')
            if file and allowed_file(file.filename):
                try:
                    file_data = file.read()
                    chatgpt_data = get_chatgpt_response_from_data(file_data)
                    # Save the ChatGPT response to the database (stored as JSON string)
                    new_response = ChatGPTResponse(response_text=json.dumps(chatgpt_data))
                    db.session.add(new_response)
                    db.session.commit()
                    return jsonify({
                        "chatgpt_response": chatgpt_data,
                        "response_id": new_response.id
                    })
                except Exception as e:
                    print(f"Error processing ChatGPT response: {str(e)}")
                    return jsonify({"error": str(e)}), 500
            return jsonify({"error": "Invalid file"}), 400

        # ----- Form Submission branch -----
        try:
            title = request.form.get('title')
            description = request.form.get('description')
            company = request.form.get('company')
            phone = request.form.get('phone')
            price = request.form.get('price')
            keywords = request.form.get('keywords')
            email = request.form.get('email')  # if provided
            # Process comma-separated locations (if provided)
            locations_input = request.form.get('locations')
            if locations_input:
                locations_list = [loc.strip() for loc in locations_input.split(',')]
                locations_str = ", ".join(locations_list)
            else:
                locations_str = ""
            
            ad = Ad(
                title=title,
                description=description,
                company_name=company,
                phone=phone,
                price=price,
                keywords=keywords,
                locations=locations_str,
                email=email
            )
            db.session.add(ad)
            db.session.commit()

            # Save uploaded image (if exists)
            file = request.files.get('file')
            if file and allowed_file(file.filename):
                filename = secure_filename(file.filename)
                file_relative_path = os.path.join('uploads', filename)  # Relative path
                file_save_path = os.path.join(app.root_path, 'static', file_relative_path)
                file.save(file_save_path)

                image = Image(
                    file_path=file_relative_path,  # Store the relative path in the database
                    file_type=filename.rsplit('.', 1)[1].lower(),
                    date_taken=datetime.utcnow(),
                    ad_id=ad.id
                )
                db.session.add(image)
                db.session.commit()

            flash("Ad submitted successfully!", "success")
            return redirect(url_for("user_dashboard"))

        except Exception as e:
            flash(f"Error submitting ad: {e}", "danger")
            return redirect(url_for("submit_ad"))

    return render_template("submit_ad.html")

@app.route("/feedback", methods=["POST"])
def submit_feedback():
    if "username" not in session:
        flash("Login required!", "danger")
        return redirect(url_for("index"))

    response_id = request.form.get('response_id')
    feedback_text = request.form.get('feedback')
    
    if response_id:
        response = ChatGPTResponse.query.get(response_id)
        if response:
            response.feedback = feedback_text
            db.session.commit()
            flash("Feedback saved!", "success")
            return redirect(url_for('user_dashboard'))
    
    flash("Invalid feedback!", "danger")
    return redirect(url_for('user_dashboard'))

@app.route("/delete/<int:ad_id>", methods=["POST"])
def delete_ad(ad_id):
    if "username" not in session:
        flash("Login required!", "danger")
        return redirect(url_for("index"))

    ad = Ad.query.get_or_404(ad_id)
    try:
        for image in ad.images:
            # Build the full file system path
            image_full_path = os.path.join(app.root_path, 'static', image.file_path)
            if os.path.exists(image_full_path):
                os.remove(image_full_path)
            db.session.delete(image)
        db.session.delete(ad)
        db.session.commit()
        flash("Ad deleted!", "success")
    except Exception as e:
        db.session.rollback()
        flash(f"Error: {str(e)}", "danger")
    return redirect(url_for('user_dashboard'))

@app.route("/edit/<int:ad_id>", methods=["GET", "POST"])
def edit_ad(ad_id):
    if "username" not in session:
        flash("Login required!", "danger")
        return redirect(url_for("index"))

    ad = Ad.query.get_or_404(ad_id)
    if request.method == "POST":
        try:
            ad.title = request.form.get('title')
            ad.description = request.form.get('description')
            ad.company_name = request.form.get('company')
            ad.phone = request.form.get('phone')
            ad.price = request.form.get('price')
            ad.keywords = request.form.get('keywords')
            ad.email = request.form.get('email')
            locations_input = request.form.get('locations')
            if locations_input:
                locations_list = [loc.strip() for loc in locations_input.split(',')]
                ad.locations = ", ".join(locations_list)
            else:
                ad.locations = ""
            db.session.commit()
            flash("Ad updated!", "success")
        except Exception as e:
            db.session.rollback()
            flash(f"Error: {str(e)}", "danger")
        return redirect(url_for('user_dashboard'))
    return render_template("edit.html", ad=ad)

if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=True)
