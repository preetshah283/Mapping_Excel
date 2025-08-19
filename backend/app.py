from flask import Flask, render_template, request, redirect, url_for, flash, session, jsonify
import pandas as pd
import os
from dotenv import load_dotenv
import mysql.connector
import logging

load_dotenv()

logging.basicConfig(level=logging.DEBUG, format="%(asctime)s - %(levelname)s - %(message)s")

app = Flask(__name__)
app.secret_key = os.urandom(24)
app.config['UPLOAD_FOLDER'] = 'uploads'
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

def get_db_connection():
    try:
        connection = mysql.connector.connect(
            host=os.getenv('DB_host', 'localhost'),
            user=os.getenv('DB_user'),
            password=os.getenv('DB_password'),
            database=os.getenv('DB_name', 'classroom_details')
        )
        return connection
    except mysql.connector.Error as err:
        logging.error(f"Database connection failed: {err}")
        exit()

def get_db_headers():
    connection = get_db_connection()
    headers = []
    print("get_db_headers called")
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT Header_Name FROM Master_Headers")
            headers = [row[0] for row in cursor.fetchall()]
    except Exception as e:
        logging.error(f"Error fetching DB headers: {e}")
    finally:
        connection.close()
    return headers

@app.route("/get_all_headers", methods=["GET"])
def get_all_headers():
    try:
        db_headers = get_db_headers()
        return jsonify({"headers": db_headers})
    except Exception as e:
        logging.error(f"Error fetching all headers: {e}")
        return jsonify({"error": "Failed to fetch headers"}), 500


@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        if 'excel_file' not in request.files:
            flash('No file part')
            return redirect(request.url)

        file = request.files['excel_file']
        if file.filename == '':
            flash('No selected file')
            return redirect(request.url)

        if file and file.filename.rsplit('.', 1)[1].lower() in {'xlsx'}:
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
            file.save(filepath)

            try:
                df = pd.read_excel(filepath)
                session['file_headers'] = df.columns.tolist()  # Store headers in session
                session['uploaded_file_path'] = filepath  # Store file path in session
                
                logging.debug(f"Session file_headers set: {session.get('file_headers')}")
                logging.debug(f"Session uploaded_file_path set: {session.get('uploaded_file_path')}")

                # os.remove(filepath)  # Clean up file after reading
                flash('File uploaded successfully!')
                return redirect(url_for('index'))  # Redirect to prevent resubmission

            except Exception as e:
                logging.error(f"Error reading excel file: {e}")
                flash(f"Error reading excel file: {e}")
                return redirect(request.url)
        
    file_headers = session.get('file_headers', None) # Retrieve headers from session
    db_headers = []
    if file_headers: 
        db_headers = get_db_headers()

    # Log session before rendering the template to ensure it's persisted correctly
    logging.debug(f"Session before rendering: {session}")
    return render_template("index.html", file_headers=file_headers, db_headers=db_headers)


@app.route("/add_header", methods=["POST"])
def add_header():
    new_header = request.form.get("new_header").strip()

    if not new_header:
        return jsonify({"error": "Header name is required"}), 400

    connection = get_db_connection()
    try:
        with connection.cursor() as cursor:
            try:
                cursor.execute("SELECT 1 FROM Master_Headers WHERE Header_Name = %s", (new_header,))
                if cursor.fetchone():
                    return jsonify({"error": f"Header '{new_header}' already exists"}), 400
            
                cursor.execute("INSERT INTO Master_Headers (Header_Name) VALUES (%s)", (new_header,))
                connection.commit()

                cursor.execute("SELECT LAST_INSERT_ID()")
                header_id = cursor.fetchone()[0]

                return jsonify({"success": "Header added", "header": new_header, "header_id": header_id}) # Return header_id
            
            except mysql.connector.errors.IntegrityError:
                connection.rollback()
                return jsonify({"error": f"Header '{new_header}' already exists"}), 400
            
            except Exception as e:
                connection.rollback()
                logging.error(f"Error adding new header: {e}")
                return jsonify({"error": f"Error adding header: {e}"}), 500
    finally:
        connection.close()

# @app.route("/clear_headers", methods=["POST"])
# def clear_headers():
#     session.pop('file_headers', None)
#     return jsonify({"message": "Headers cleared"})


@app.route("/map_headers", methods=["POST"])
def map_headers():
    mappings = []
    file_headers = session.get('file_headers', [])
    uploaded_file_path = session.get('uploaded_file_path')  # Retrieve file path from session

    logging.debug(f"Session file_headers: {file_headers}")
    logging.debug(f"Session uploaded_file_path: {uploaded_file_path}")
    # logging.warning(f"Session state before validation: file_headers={file_headers}, uploaded_file_path={uploaded_file_path}")


    if not uploaded_file_path or not file_headers:
        flash("Session expired or file not uploaded!")
        return redirect(url_for('index'))

    try:
        # Use pandas to get sheet names
        excel_file = pd.ExcelFile(uploaded_file_path)
        sheet_name = excel_file.sheet_names[0]  # Assume the first sheet for simplicity

        # Create mappings from form data
        for header in file_headers:
            mapped_header = request.form.get(f"mapping_{header}")
            if mapped_header:
                mappings.append({
                    "Master_header": mapped_header,
                    "Mapped_header": header,
                    "Sheet_Name": sheet_name,
                    "File_path": uploaded_file_path,
                    "File_name": os.path.basename(uploaded_file_path)
                })
        print(mappings)
        connection = get_db_connection()
        with connection.cursor() as cursor:
            for mapping in mappings:
                # Fetch MasterHeader_ID
                cursor.execute("SELECT Header_ID FROM Master_Headers WHERE Header_Name = %s", (mapping["Master_header"],))
                result = cursor.fetchone()
                if result:
                    mapping["MasterHeader_ID"] = result[0]
                    # Insert into database
                    cursor.execute(
                        """
                        INSERT INTO Mapped_Fields (Master_Header, MasterHeader_ID, Mapped_header, Sheet_Name, File_path, File_name)      
                        VALUES (%s, %s, %s, %s, %s, %s)
                        """,
                        (mapping["Master_header"], mapping["MasterHeader_ID"], mapping["Mapped_header"], mapping["Sheet_Name"], mapping["File_path"], mapping["File_name"])
                    )

            connection.commit()
            flash("Mappings saved successfully!")


            # Clear file_headers after saving mappings
            session.pop('file_headers', None)
            print(file_headers)
            logging.debug("file_headers cleared after saving mappings.")

    except Exception as e:
        logging.error(f"Error saving mappings: {e}")
        flash(f"Error saving mappings: {e}")
    finally:
        connection.close()
    return redirect(url_for('index'))


if __name__ == "__main__":
    app.run(debug=True)