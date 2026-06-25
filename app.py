import os
import uuid
from datetime import datetime
import pandas as pd
from xhtml2pdf import pisa
from flask import Flask, render_template, request, jsonify, send_from_directory, session, redirect, url_for

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = os.path.join('static', 'uploads')
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024

app.secret_key = 'crafty_ai_super_secret_prototype_key'

ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "password123"

MOCK_HISTORY = [
    {"id": "CERT-84920", "name": "Anuska Sharma", "title": "Coffee Addiction Champion", "org": "DevCafé Labs", "date": "2026-06-24", "category": "Casual"},
    {"id": "CERT-11029", "name": "Rahul Verma", "title": "Python Bootcamp", "org": "ABC Institute", "date": "2026-06-20", "category": "Academic"},
]

DEFAULT_CITATIONS = {
    "Professional": "This certificate is proudly presented in recognition of exceptional dedication, unmatched operational excellence, and outstanding achievement within the organization.",
    "Formal": "This document certifies that the recipient has satisfactorily fulfilled all requirements and demonstrated outstanding proficiency in the designated course of study.",
    "Funny": "Awarded for extraordinary commitment to caffeine-powered excellence, an unmatched ability to transform coffee into functional logic, and surviving long-drawn production sprints.",
    "Inspirational": "In honor of your relentless pursuit of knowledge, courage to break creative boundaries, and burning desire to build a brighter technological tomorrow."
}

# Ensure upload folders exist
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# --- Routes ---

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    error = None
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
            session['logged_in'] = True
            return redirect(url_for('admin'))
        else:
            error = "Invalid structural credentials. Please try again."
    return render_template('admin_login.html', error=error)

@app.route('/admin/logout')
def admin_logout():
    session.pop('logged_in', None)
    return redirect(url_for('admin_login'))

@app.route('/admin')
def admin():
    # FIX: Removed the duplicate unsecured /admin route that existed below.
    # This single route now handles authentication correctly.
    if not session.get('logged_in'):
        return redirect(url_for('admin_login'))
    return render_template('admin.html', history=MOCK_HISTORY, citations=DEFAULT_CITATIONS)

@app.route('/generator')
def generator():
    method = request.args.get('method', 'manual')
    return render_template('generator.html', method=method)

@app.route('/extraction')
def extraction():
    return render_template('extraction.html')

@app.route('/bulk')
def bulk():
    return render_template('bulk.html')

# --- API Endpoints ---

@app.route('/api/generate-citation', methods=['POST'])
def api_generate_citation():
    data = request.json or {}
    tone = data.get('tone', 'Professional')
    award_name = data.get('award_name', 'Achievement')
    base_text = DEFAULT_CITATIONS.get(tone, DEFAULT_CITATIONS['Professional'])
    customized = f"This certificate for {award_name} is dynamically compiled. {base_text}"
    return jsonify({"citation": customized})

@app.route('/api/extract-text', methods=['POST'])
def api_extract_text():
    data = request.json or {}
    raw_text = data.get('text', '')
    
    # Dynamic Split-Parser Logic:
    # Works perfectly for standard structures like: "[Name] successfully completed [Course] organized by [Org] on [Date]."
    name = "Recipient Name"
    title = "Course/Event Title"
    org = "Organizing Institution"
    date = datetime.today().strftime('%Y-%m-%d')

    try:
        if "successfully completed" in raw_text:
            # Extract everything before "successfully completed" as the Name
            name = raw_text.split("successfully completed")[0].strip()
            
            remainder = raw_text.split("successfully completed")[1]
            
            # Extract Course Title between "the" and "organized by"
            if "organized by" in remainder:
                course_part = remainder.split("organized by")[0].strip()
                if course_part.lower().startswith("the "):
                    course_part = course_part[4:]
                title = course_part
                
                org_date_part = remainder.split("organized by")[1].strip()
                
                # Extract Organization and Date assuming "on" separates them
                if "on" in org_date_part:
                    org = org_date_part.split("on")[0].strip()
                    date_raw = org_date_part.split("on")[1].replace(".", "").strip()
                    date = date_raw
                else:
                    org = org_date_part
    except Exception as e:
        # Fallback to defaults if text format varies drastically
        pass

    parsed = {
        "name": name,
        "title": title,
        "org": org,
        "date": date,
        "cert_id": f"CRT-{uuid.uuid4().hex[:6].upper()}"
    }
    return jsonify(parsed)

@app.route('/api/upload-csv', methods=['POST'])
def api_upload_csv():
    if 'file' not in request.files:
        return jsonify({"error": "No file uploaded"}), 400
    file = request.files['file']
    if file.filename == '':
        return jsonify({"error": "Empty filename"}), 400
    if file and file.filename.endswith('.csv'):
        df = pd.read_csv(file)
        required = ['Name', 'Course']
        if not all(col in df.columns for col in required):
            return jsonify({"error": "CSV must have 'Name' and 'Course' columns"}), 400
        records = df.to_dict(orient='records')
        generated = []
        for row in records:
            cert_id = f"CRT-{uuid.uuid4().hex[:6].upper()}"
            generated.append({
                "id": cert_id,
                "name": row['Name'],
                "title": row['Course'],
                "org": "System Bulk Issuer",
                "date": datetime.today().strftime('%Y-%m-%d')
            })
            MOCK_HISTORY.append({
                "id": cert_id, "name": row['Name'], "title": row['Course'],
                "org": "System Bulk Issuer", "date": datetime.today().strftime('%Y-%m-%d'), "category": "Bulk Processing"
            })
        return jsonify({"success": True, "count": len(generated), "data": generated})
    return jsonify({"error": "Invalid format"}), 400

@app.route('/api/export-pdf', methods=['POST'])
def api_export_pdf():
    data = request.form
    html_content = render_template(
        'certificate_pdf.html',
        theme=data.get('theme', 'academic'),
        title=data.get('title', 'Certificate of Achievement'),
        name=data.get('name', 'John Doe'),
        org=data.get('org', 'Organization Name'),
        date=data.get('date', '2026-06-24'),
        cert_id=data.get('cert_id', 'CRT-12345'),
        citation=data.get('citation', ''),
        signature=data.get('signature', 'Authorized Signatory')
    )
    pdf_filename = f"certificate_{data.get('cert_id', 'output')}.pdf"
    pdf_path = os.path.join(app.config['UPLOAD_FOLDER'], pdf_filename)
    with open(pdf_path, "w+b") as result_file:
        pisa_status = pisa.CreatePDF(html_content, dest=result_file)
    if pisa_status.err:
        return "PDF Generation Error", 500
    return send_from_directory(app.config['UPLOAD_FOLDER'], pdf_filename, as_attachment=True)

if __name__ == '__main__':
    app.run(debug=True, port=5000)