from flask import (
    Flask,
    render_template,
    request,
    redirect,
    session
)
import os
from extraction.pdf_extractor import extract_bmr_data
from flask import send_file
from reports.pdf_report import generate_report
from extraction.document_extractor import extract_document_data
import csv
from datetime import datetime
import csv
from extraction.barcode_extractor import extract_barcode
from validation.barcode_validator import validate_barcode
from extraction.barcode_parser import parse_barcode
from ocr.artwork_ocr_extractor import extract_artwork_ocr_fields
from datetime import datetime

app = Flask(__name__)

app.secret_key = "true_art_secret_key"

UPLOAD_FOLDER = 'uploads'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
uploaded_filename = ""
uploaded_artwork = ""
bmr_data = {}
artwork_data = {}
artwork_barcode = ""
barcode_raw_data = ""
barcode_parsed_data = {}

total_bmrs = 0
total_reports = 0
total_mismatches = 1

bmr_data = {}

artwork_data = {}

bmr_barcode_data = {}
artwork_barcode_data = {}
barcode_validation_results = {}

def normalize_value(value):

    value = str(value).strip()

    # Convert DD.MM.YYYY → YYYY-MM-DD
    try:
        return datetime.strptime(
            value,
            "%d.%m.%Y"
        ).strftime("%Y-%m-%d")
    except:
        pass

    # Keep YYYY-MM-DD as standard format
    try:
        return datetime.strptime(
            value,
            "%Y-%m-%d"
        ).strftime("%Y-%m-%d")
    except:
        pass

    return value.lower()

def save_validation_history(
        bmr_file,
        artwork_file,
        status,
        matches,
        mismatches):

    with open(
    "validation_history.csv",
    mode="a",
    newline="",
    encoding="utf-8"
    ) as file:

        writer = csv.writer(file)

        writer.writerow([
            datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            bmr_file,
            artwork_file,
            status,
            matches,
            mismatches
        ])

@app.route('/login', methods=['GET', 'POST'])
def login():

    if session.get('logged_in'):
        return redirect('/department')

    if request.method == 'POST':

        username = request.form.get('username')
        password = request.form.get('password')

        if username == "admin" and password == "admin123":

            session['logged_in'] = True
            return redirect('/department')

        return render_template(
            'login.html',
            error="Invalid Username or Password"
        )

    return render_template('login.html')

@app.route('/logout')
def logout():

    session.clear()

    return redirect('/login')

@app.route('/department')
def department():

    if not session.get('logged_in'):
        return redirect('/login')

    return render_template('department.html')

@app.route('/select-department/<dept>')
def select_department(dept):

    session['department'] = dept

    return redirect('/')

@app.route('/')
def dashboard():

    if not session.get('logged_in'):
        return redirect('/login')

    if not session.get('department'):
        return redirect('/department')

    total_validations = 0
    approved_count = 0
    review_count = 0

    try:

        with open(
            "validation_history.csv",
            mode="r",
            encoding="utf-8"
        ) as file:

            reader = csv.reader(file)

            next(reader, None)

            for row in reader:

                total_validations += 1

                if row[3] == "APPROVED":
                    approved_count += 1

                elif row[3] == "REVIEW REQUIRED":
                    review_count += 1

    except FileNotFoundError:
        pass

    return render_template(
        'dashboard.html',
        total_validations=total_validations,
        approved_count=approved_count,
        review_count=review_count
    )


@app.route('/upload-bmr', methods=['GET', 'POST'])
def upload_bmr():

    if not session.get('logged_in'):
        return redirect('/login')

    if not session.get('department'):
        return redirect('/department')

    global uploaded_filename
    global total_bmrs
    global bmr_data

    if request.method == 'POST':

        file = request.files['bmr_file']

        if file.filename != '':

            department = session.get('department')

            filepath = os.path.join(
                app.config['UPLOAD_FOLDER'],
                department,
                file.filename
            )

            os.makedirs(
                os.path.dirname(filepath),
                exist_ok=True
            )

            file.save(filepath)

            uploaded_filename = file.filename

            total_bmrs += 1

            bmr_data = extract_document_data(filepath)

            print("\n===== BMR DATA =====")
            print(bmr_data)
            print("====================\n")

            return redirect('/bmr-details')

    return render_template('upload_bmr.html')


@app.route('/upload-artwork', methods=['GET', 'POST'])
def upload_artwork():

    if not session.get('logged_in'):
        return redirect('/login')

    if not session.get('department'):
        return redirect('/department')

    global uploaded_artwork
    global artwork_data

    if request.method == 'POST':

        file = request.files['artwork_file']

        if file.filename != '':

            department = session.get('department')

            filepath = os.path.join(
                app.config['UPLOAD_FOLDER'],
                department,
                file.filename
            )

            file.save(filepath)

            uploaded_artwork = file.filename

            from PIL import Image
            import pytesseract

            from PIL import Image

            image = Image.open(filepath)

            image = image.rotate(90, expand=True)

            image.save("debug_rotated_artwork.png")

            artwork_text = pytesseract.image_to_string(
                image,
                config='--psm 6'
            )

            print("\n===== ARTWORK OCR =====")
            print(artwork_text)
            print("=======================\n")

            artwork_data = extract_artwork_ocr_fields(
                artwork_text
            )

            print("\n===== EXTRACTED ARTWORK DATA =====")
            print(artwork_data)
            print("==================================")

            print("Artwork Data:", artwork_data)

            global artwork_barcode
            global artwork_barcode_data
            global barcode_validation_results
            global bmr_barcode_data

            artwork_barcode = extract_barcode(filepath)

            print("Detected Barcode:", artwork_barcode)

            global barcode_parsed_data

            barcode_parsed_data = parse_barcode(
                artwork_barcode
            )

            print(
                "Parsed Barcode:",
                barcode_parsed_data
            )

            matches = 0
            mismatches = 0

            for field in bmr_data:

                bmr_value = bmr_data.get(field, "")
                artwork_value = artwork_data.get(field, "")

                normalized_bmr = normalize_value(bmr_value)
                normalized_artwork = normalize_value(artwork_value)

                if normalized_bmr == normalized_artwork:
                    matches += 1
                else:
                    mismatches += 1

            validation_status = (
                "APPROVED"
                if mismatches == 0
                else "REVIEW REQUIRED"
            )

            save_validation_history(
                uploaded_filename,
                uploaded_artwork,
                validation_status,
                matches,
                mismatches
            )

            return redirect('/validation-report')

    return render_template('upload_artwork.html')


@app.route('/bmr-details')
def bmr_details():

    if not session.get('logged_in'):
        return redirect('/login')
    
    if not session.get('department'):
        return redirect('/department')

    return render_template(
        'bmr_details.html',
        filename=uploaded_filename,
        bmr_data=bmr_data
    )


@app.route('/validation-report')
def validation_report():

    if not session.get('logged_in'):
        return redirect('/login')
    
    if not session.get('department'):
        return redirect('/department')

    matches = 0
    mismatches = 0
    not_found = 0

    comparison_results = []

    for field in bmr_data:

        bmr_value = str(
            bmr_data.get(field, "")
        ).strip()

        artwork_value = str(
            artwork_data.get(field, "")
        ).strip()

        if artwork_value == "":
            status = "Not Found"
            not_found += 1

        elif normalize_value(bmr_value) == normalize_value(artwork_value):

            status = "Match"
            matches += 1

        else:

            status = "Mismatch"
            mismatches += 1

        comparison_results.append({

            "field": field,
            "bmr": bmr_value,
            "artwork": artwork_value,
            "status": status

        })

    if mismatches == 0:
        validation_status = "APPROVED"
    else:
        validation_status = "REVIEW REQUIRED"

    validation_id = datetime.now().strftime(
        "VAL-%Y%m%d-%H%M%S"
    )
    validation_time = datetime.now().strftime(
        "%d-%m-%Y %H:%M:%S"
    )

    


    return render_template(
        'validation_report.html',
        bmr_file=uploaded_filename,
        artwork_file=uploaded_artwork,
        results=comparison_results,
        matches=matches,
        mismatches=mismatches,
        validation_status=validation_status,
        artwork_barcode=artwork_barcode,
        validation_id=validation_id,
        validation_time=validation_time,
        not_found=not_found,
    )


@app.route('/download-report')
def download_report():

    comparison_results = []

    matches = 0
    mismatches = 0
    not_found = 0

    for field in bmr_data:

        bmr_value = bmr_data.get(field, "")
        artwork_value = artwork_data.get(field, "")

        normalized_bmr = normalize_value(bmr_value)
        normalized_artwork = normalize_value(artwork_value)

        if artwork_value == "":

            status = "Not Found"
            not_found += 1

        elif normalized_bmr == normalized_artwork:

            status = "Match"
            matches += 1

        else:

            status = "Mismatch"
            mismatches += 1

        comparison_results.append({
            "field": field,
            "bmr": bmr_value,
            "artwork": artwork_value,
            "status": status
        })

    validation_status = (
        "APPROVED"
        if mismatches == 0
        else "REVIEW REQUIRED"
    )

    generate_report(
        filename="validation_report.pdf",
        bmr_file=uploaded_filename,
        artwork_file=uploaded_artwork,
        results=comparison_results,
        matches=matches,
        mismatches=mismatches,
        not_found=not_found,
        status=validation_status
    )

    return send_file(
        "validation_report.pdf",
        as_attachment=True
    )

@app.route('/history')
def history():

    if not session.get('logged_in'):
        return redirect('/login')
    
    if not session.get('department'):
        return redirect('/department')

    history_data = []

    search = request.args.get("search", "")

    try:

        with open(
            "validation_history.csv",
            mode="r",
            encoding="utf-8"
        ) as file:

            reader = csv.reader(file)

            next(reader, None)

            for row in reader:

                if search:

                    if search.lower() not in row[1].lower():
                        continue

                history_data.append(row)

    except FileNotFoundError:
        pass

    return render_template(
        "history.html",
        history_data=history_data,
        search=search
    )

@app.route('/download-history')
def download_history():

    return send_file(
        "validation_history.csv",
        as_attachment=True
    )


import os

if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 5000))
    )