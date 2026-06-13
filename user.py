from flask import Flask, request, render_template, redirect, url_for, flash, jsonify
from flask_sqlalchemy import SQLAlchemy
from werkzeug.utils import secure_filename
import os
from datetime import datetime
import base64
from openai import OpenAI  # Using the style from your sample code

app = Flask(__name__)
# Configure SQLite database and file upload folder
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///ads.db'
app.config['UPLOAD_FOLDER'] = os.path.join('static', 'uploads')
app.config['ALLOWED_EXTENSIONS'] = {'png', 'jpg', 'jpeg', 'gif'}
app.secret_key =REDACTED_SECRET

db = SQLAlchemy(app)

# --------------------------
# Database Models (Schema)
# --------------------------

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
    locations = db.Column(db.String(200))  # Comma-separated list of locations
    # Relationship: one ad can have one or more images.
    images = db.relationship('Image', backref='ad', lazy=True)

class Image(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    file_path = db.Column(db.String(200))  # URL/path for the image file
    file_type = db.Column(db.String(20), nullable=True)
    date_taken = db.Column(db.DateTime, nullable=True)
    geo_data = db.Column(db.String(255), nullable=True)
    ad_id = db.Column(db.Integer, db.ForeignKey('ad.id'), nullable=False)

# New model to store ChatGPT responses and later feedback
class ChatGPTResponse(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    response_text = db.Column(db.Text, nullable=False)
    feedback = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

# --------------------------
# Helper Function
# --------------------------
def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in app.config['ALLOWED_EXTENSIONS']

# Ensure the upload folder exists
if not os.path.exists(app.config['UPLOAD_FOLDER']):
    os.makedirs(app.config['UPLOAD_FOLDER'])

# --------------------------
# ChatGPT API Integration
# --------------------------
client = OpenAI(REDACTED_SECRET_ASSIGNMENT =REDACTED_SECRET

def get_chatgpt_response_from_data(file_data):
    """
    Accepts raw file data, encodes it to Base64, truncates the encoded string,
    builds a prompt with a schema, calls the ChatGPT API, and returns the response.
    """
    b64_image = base64.b64encode(file_data).decode("utf-8")
    # Truncate the Base64 string to reduce token count (adjust length as needed)
    truncated_b64 = b64_image

    prompt = (
        "Analyze the following image (Base64 encoded, truncated) and extract advertisement details "
        "in JSON format with the schema:\n\n"
        "{\n"
        '  "ads": [\n'
        "    {\n"
        '      "Title": "Advertisement Title",\n'
        '      "Description": "Detailed Description",\n'
        '      "Ad Type": "Business Advertisement",\n'
        '      "Company Name": "Company Name",\n'
        '      "Phone": "Contact Number",\n'
        '      "Owner": null,\n'
        '      "Property Location": [{"Address": "Address Here"}],\n'
        '      "Business Location": [{"Address": "Business Address Here"}],\n'
        '      "Price": "Price Details",\n'
        '      "Rate": "Applicable Rate",\n'
        '      "website_link": null,\n'
        '      "Instagram": null,\n'
        '      "Email": "business@email.com",\n'
        '      "Industry Classification": {\n'
        '         "Industry": "Industry Type",\n'
        '         "Category": "Primary Category",\n'
        '         "Sub Category": "Subcategory",\n'
        '         "Sub Sub Category": "Further Details",\n'
        '         "Classification": "Service"\n'
        "      },\n"
        '      "Keywords": ["keyword1", "keyword2"],\n'
        '      "service_area": "Business Location"\n'
        "    }\n"
        "  ]\n"
        "}\n\n"
        "If a field is not available, return null.\n\n"
        "Here is the truncated image data:\n" + truncated_b64
    )
    
    completion = client.chat.completions.create(
        model="gpt-4-turbo",
        messages=[
            {"role": "system", "content": "You are an assistant that extracts structured advertisement details from image data."},
            {"role": "user", "content": prompt}
        ]
    )
    return completion.choices[0].message.content

# --------------------------
# Single Route: Ad Submission & Image Analysis
# --------------------------
@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        # Check if this is an AJAX request (we use a custom header)
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            file = request.files.get('file')
            if file and allowed_file(file.filename):
                file_data = file.read()
                try:
                    chatgpt_response_text = get_chatgpt_response_from_data(file_data)
                    # Save the ChatGPT response to the database
                    new_response = ChatGPTResponse(response_text=chatgpt_response_text)
                    db.session.add(new_response)
                    db.session.commit()
                    response_id = new_response.id
                except Exception as e:
                    chatgpt_response_text = f"Error retrieving ChatGPT response: {str(e)}"
                    response_id = None
                return jsonify({"chatgpt_response": chatgpt_response_text, "response_id": response_id})
            else:
                return jsonify({"chatgpt_response": "No valid file provided."}), 400

        # Otherwise, process the full form submission for creating an ad.
        title = request.form.get('title')
        description = request.form.get('description')
        category = request.form.get('category')
        company = request.form.get('company')
        phone = request.form.get('phone')
        price = request.form.get('price')
        keywords = request.form.get('keywords')
        locations_list = request.form.getlist('locations[]')
        locations = ", ".join(locations_list)

        # Create a new Ad record
        ad = Ad(
            title=title,
            description=description,
            company_name=company,
            phone=phone,
            price=price,
            keywords=keywords,
            locations=locations
        )
        db.session.add(ad)
        db.session.commit()  # Commit to generate ad.id for the foreign key

        # Handle image file upload (input field name is "file")
        file = request.files.get('file')
        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(file_path)
            image_url = url_for('static', filename='uploads/' + filename)
            
            # Create a new Image record associated with this ad
            image = Image(
                file_path=image_url,
                file_type=filename.rsplit('.', 1)[1].lower(),
                date_taken=datetime.utcnow(),
                ad_id=ad.id
            )
            db.session.add(image)
            db.session.commit()
        
        flash("Ad created successfully!", "success")
        return redirect(url_for('index'))
    
    # For GET requests, render the page with the list of ads.
    ads = Ad.query.all()
    return render_template('index.html', ads=ads)

# --------------------------
# Route to handle feedback submission for ChatGPT responses
# --------------------------
@app.route('/feedback', methods=['POST'])
def submit_feedback():
    response_id = request.form.get('response_id')
    feedback_text = request.form.get('feedback')
    if not response_id:
        flash("No response id provided", "error")
        return redirect(url_for('index'))
    chatgpt_response = ChatGPTResponse.query.get(response_id)
    if not chatgpt_response:
        flash("ChatGPT response not found", "error")
        return redirect(url_for('index'))
    chatgpt_response.feedback = feedback_text
    db.session.commit()
    flash("Feedback submitted. Thank you!", "success")
    return redirect(url_for('index'))

# --------------------------
# Other routes: delete and edit ad remain unchanged
# --------------------------
@app.route('/delete/<int:ad_id>', methods=['POST'])
def delete_ad(ad_id):
    ad = Ad.query.get_or_404(ad_id)
    # Delete associated images from disk and database
    for image in ad.images:
        image_filename = image.file_path.split('/')[-1]
        full_path = os.path.join(app.config['UPLOAD_FOLDER'], image_filename)
        if os.path.exists(full_path):
            os.remove(full_path)
        db.session.delete(image)
    db.session.delete(ad)
    db.session.commit()
    flash("Ad deleted successfully!", "success")
    return redirect(url_for('index'))

@app.route('/edit/<int:ad_id>', methods=['GET', 'POST'])
def edit_ad(ad_id):
    ad = Ad.query.get_or_404(ad_id)
    if request.method == 'POST':
        ad.title = request.form.get('title')
        ad.description = request.form.get('description')
        ad.company_name = request.form.get('company')
        ad.phone = request.form.get('phone')
        ad.price = request.form.get('price')
        ad.keywords = request.form.get('keywords')
        locations_list = request.form.getlist('locations[]')
        ad.locations = ", ".join(locations_list)

        file = request.files.get('file')
        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(file_path)
            image_url = url_for('static', filename='uploads/' + filename)
            if ad.images:
                ad.images[0].file_path = image_url
                ad.images[0].file_type = filename.rsplit('.', 1)[1].lower()
                ad.images[0].date_taken = datetime.utcnow()
            else:
                image = Image(
                    file_path=image_url,
                    file_type=filename.rsplit('.', 1)[1].lower(),
                    date_taken=datetime.utcnow(),
                    ad_id=ad.id
                )
                db.session.add(image)
        db.session.commit()
        flash("Ad updated successfully!", "success")
        return redirect(url_for('index'))
    return render_template('edit.html', ad=ad)

if __name__ == '__main__':
    with app.app_context():
        db.create_all()  # Create tables if they don't exist
    app.run(debug=True)
