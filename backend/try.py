# # from flask import Flask, render_template, request, redirect, url_for, flash, session, jsonify
# # import pandas as pd
# # import os
# # from dotenv import load_dotenv
# # import mysql.connector
# # import logging

# # # ... (other imports and setup)

# # @app.route("/add_header", methods=["POST"])
# # def add_header():
# #     new_header = request.form.get("new_header")
# #     if not new_header:
# #         return jsonify({"error": "Header name is required"}), 400

# #     connection = get_db_connection()
# #     try:
# #         with connection.cursor() as cursor:
# #             try:
# #                 cursor.execute("INSERT INTO Master_Headers (Header_Name) VALUES (%s)", (new_header,))
# #                 connection.commit()
# #                 # Get the newly inserted Header_ID
# #                 cursor.execute("SELECT LAST_INSERT_ID()")
# #                 header_id = cursor.fetchone()[0]
# #                 return jsonify({"success": "Header added", "header": new_header, "header_id": header_id})
# #             except mysql.connector.errors.IntegrityError:
# #                 connection.rollback()
# #                 return jsonify({"error": f"Header '{new_header}' already exists"}), 400
# #             except Exception as e:
# #                 connection.rollback()
# #                 logging.error(f"Error adding new header: {e}")
# #                 return jsonify({"error": f"Error adding header: {e}"}), 500
# #     finally:
# #         connection.close()


# # @app.route("/map_headers", methods=["POST"])
# # def map_headers():
# #     mappings = []  # List of dictionaries for mappings
# #     file_headers = session.get('file_headers', [])

# #     for header in file_headers:
# #         mapped_header = request.form.get(f"mapping_{header}")
# #         if mapped_header:
# #             mappings.append({
# #                 "OG_header": header,
# #                 "Mapped_header": mapped_header,
# #                 "Sheet_Name": "Uploaded_File"
# #             })

# #     connection = get_db_connection()
# #     try:
# #         with connection.cursor() as cursor:
# #             for mapping in mappings:
# #                 sql = "SELECT Header_ID FROM Master_Headers WHERE Header_Name = %s"
# #                 cursor.execute(sql, (mapping["Mapped_header"],))
# #                 result = cursor.fetchone()
# #                 if result:
# #                     mapping["MasterHeader_ID"] = result[0]
# #                     sql = "INSERT INTO Mapped_Fields (OG_Header, MasterHeader_ID, Mapped_header, Sheet_Name) VALUES (%s, %s, %s, %s)"
# #                     val = (mapping["OG_header"], mapping["MasterHeader_ID"], mapping["Mapped_header"], mapping["Sheet_Name"])
# #                     cursor.execute(sql, val)

# #             connection.commit()
# #             flash("Mappings saved successfully!")
# #     except Exception as e:
# #         connection.rollback()
# #         logging.error(f"Error saving mappings: {e}")
# #         flash(f"Error saving mappings: {e}")
# #     finally:
# #         connection.close()
# #     return redirect(url_for('index'))

# # # ... (rest of the code)


# function populateDropdown(selectElement, headers) {
#     // Clear existing options
#     selectElement.innerHTML = '<option value="">Select a header</option><option value="">(Ignore)</option>';
#     headers.forEach(header => {
#         const option = document.createElement("option");
#         option.value = header;
#         option.text = header;
#         selectElement.add(option);
#     });
# }

# function addHeader(header) {
#     fetch('/add_header', {
#         method: 'POST',
#         headers: {
#             'Content-Type': 'application/x-www-form-urlencoded',
#         },
#         body: 'new_header=' + encodeURIComponent(header)
#     })
#     .then(response => response.json())
#     .then(data => {
#         if (data.success) {
#             alert(data.success);
#             fetchAndPopulate();  // Refresh all dropdowns
#         } else if (data.error) {
#             alert(data.error);
#         }
#     })
#     .catch(error => {
#         console.error("Error:", error);
#         alert("An error occurred while adding the header.");
#     });
# }

# function fetchAndPopulate() {  // Function to fetch and populate
#     fetch('/get_all_headers')
#         .then(response => response.json())
#         .then(data => {
#             if (data.headers) {
#                 const selects = document.querySelectorAll('select[name^="mapping_"]');
#                 selects.forEach(select => {
#                     populateDropdown(select, data.headers);
#                 });
#             } else if (data.error) {
#                 console.error(data.error);
#                 alert("Error fetching headers.");
#             }
#         })
#         .catch(error => {
#             console.error("Error:", error);
#             alert("An error occurred while fetching headers.");
#         });
# }

# // Fetch headers on page load AND after adding a new header
# window.addEventListener('DOMContentLoaded', (event) => {
#     fetchAndPopulate();
# });



# {% for header in file_headers %}
# <div class="header-mapping">
#     <div class="file-header">{{ header }}</div>
#     <div class="db-header">
#         <select name="mapping_{{ header }}" id="select_{{ header }}">
#             <option value="">Select a header</option>
#             {% for db_header in db_headers %}
#             <option value="{{ db_header }}">{{ db_header }}</option>
#             {% endfor %}
#             <option value="">(Ignore)</option>
#         </select>
#         <button type="button" onclick="addHeader('{{ header }}')">Add New Header</button>
#     </div>
# </div>
# {% endfor %}

# function fetchAndPopulate() {
#     const selects = document.querySelectorAll('select[name^="mapping_"]');
#     const selectedValues = {};

#     // Store current selections
#     selects.forEach(select => {
#         selectedValues[select.name] = select.value;
#     });

#     // Fetch and update dropdowns
#     fetch('/get_all_headers')
#         .then(response => response.json())
#         .then(data => {
#             if (data.headers) {
#                 selects.forEach(select => {
#                     populateDropdown(select, data.headers);
#                     // Reapply previous selections
#                     if (selectedValues[select.name]) {
#                         select.value = selectedValues[select.name];
#                     }
#                 });
#             } else if (data.error) {
#                 console.error(data.error);
#                 alert("Error fetching headers.");
#             }
#         })
#         .catch(error => {
#             console.error("Error:", error);
#             alert("An error occurred while fetching headers.");
#         });
# }


# @app.route("/map_headers", methods=["POST"])
# def map_headers():
#     mappings = []  # List of dictionaries for mappings
#     file_headers = session.get('file_headers', [])
#     uploaded_file = request.files.get('excel_file')

#     if not uploaded_file:
#         flash("No file uploaded!")
#         return redirect(url_for('index'))

#     try:
#         # Use pandas to get sheet names
#         excel_file = pd.ExcelFile(uploaded_file)
#         sheet_name = excel_file.sheet_names[0]  # Assume the first sheet for simplicity

#         # Create mappings
#         for header in file_headers:
#             mapped_header = request.form.get(f"mapping_{header}")
#             if mapped_header:
#                 mappings.append({
#                     "OG_header": header,
#                     "Mapped_header": mapped_header,
#                     "Sheet_Name": sheet_name
#                 })

#         connection = get_db_connection()
#         with connection.cursor() as cursor:
#             for mapping in mappings:
#                 # Fetch MasterHeader_ID from the database
#                 sql = "SELECT Header_ID FROM Master_Headers WHERE Header_Name = %s"
#                 cursor.execute(sql, (mapping["Mapped_header"],))
#                 result = cursor.fetchone()
#                 if result:
#                     mapping["MasterHeader_ID"] = result[0]
#                     # Insert the mapping into Mapped_Fields
#                     sql = """
#                     INSERT INTO Mapped_Fields 
#                     (OG_Header, MasterHeader_ID, Mapped_header, Sheet_Name) 
#                     VALUES (%s, %s, %s, %s)
#                     """
#                     val = (mapping["OG_header"], mapping["MasterHeader_ID"], mapping["Mapped_header"], mapping["Sheet_Name"])
#                     cursor.execute(sql, val)

#             connection.commit()
#             flash("Mappings saved successfully!")
#     except Exception as e:
#         logging.error(f"Error processing file or saving mappings: {e}")
#         flash(f"Error processing file or saving mappings: {e}")
#     finally:
#         connection.close()
#     return redirect(url_for('index'))


# @app.route("/map_headers", methods=["POST"])
# def map_headers():
#     mappings = []
#     file_headers = session.get('file_headers', [])
#     uploaded_file_path = session.get('uploaded_file_path')  # Retrieve file path from session

#     if not uploaded_file_path or not file_headers:
#         flash("Session expired or file not uploaded!")
#         return redirect(url_for('index'))

#     try:
#         # Use pandas to get sheet names
#         excel_file = pd.ExcelFile(uploaded_file_path)
#         sheet_name = excel_file.sheet_names[0]  # Assume the first sheet for simplicity

#         # Create mappings from form data
#         for header in file_headers:
#             mapped_header = request.form.get(f"mapping_{header}")
#             if mapped_header:
#                 mappings.append({
#                     "OG_header": header,
#                     "Mapped_header": mapped_header,
#                     "Sheet_Name": sheet_name
#                 })

#         connection = get_db_connection()
#         with connection.cursor() as cursor:
#             for mapping in mappings:
#                 # Fetch MasterHeader_ID
#                 cursor.execute("SELECT Header_ID FROM Master_Headers WHERE Header_Name = %s", (mapping["Mapped_header"],))
#                 result = cursor.fetchone()
#                 if result:
#                     mapping["MasterHeader_ID"] = result[0]
#                     # Insert into database
#                     cursor.execute(
#                         """
#                         INSERT INTO Mapped_Fields (OG_Header, MasterHeader_ID, Mapped_header, Sheet_Name) 
#                         VALUES (%s, %s, %s, %s)
#                         """,
#                         (mapping["OG_header"], mapping["MasterHeader_ID"], mapping["Mapped_header"], mapping["Sheet_Name"])
#                     )

#             connection.commit()
#             flash("Mappings saved successfully!")
#     except Exception as e:
#         logging.error(f"Error saving mappings: {e}")
#         flash(f"Error saving mappings: {e}")
#     finally:
#         connection.close()

#     return redirect(url_for('index'))

# @app.route("/", methods=["GET", "POST"])
# def index():
#     if request.method == "POST":
#         if 'excel_file' not in request.files:
#             flash('No file part')
#             return redirect(request.url)

#         file = request.files['excel_file']
#         if file.filename == '':
#             flash('No selected file')
#             return redirect(request.url)

#         if file and file.filename.rsplit('.', 1)[1].lower() in {'xlsx'}:
#             filepath = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
#             file.save(filepath)

#             try:
#                 df = pd.read_excel(filepath)
#                 session['file_headers'] = df.columns.tolist()  # Store headers in session
#                 session['uploaded_file_path'] = filepath  # Store file path in session
                
#                 logging.debug(f"Session file_headers set: {session['file_headers']}")
#                 logging.debug(f"Session uploaded_file_path set: {session['uploaded_file_path']}")

#                 os.remove(filepath)  # Clean up file after reading
#                 flash('File uploaded successfully!')
#                 return redirect(url_for('index'))  # Redirect to prevent resubmission

#             except Exception as e:
#                 logging.error(f"Error reading excel file: {e}")
#                 flash(f"Error reading excel file: {e}")
#                 return redirect(request.url)
        
#     return render_template('index.html')

# @app.route("/map_headers", methods=["POST"])
# def map_headers():
#     mappings = []
#     file_headers = session.get('file_headers', [])
#     uploaded_file_path = session.get('uploaded_file_path')  # Retrieve file path from session

#     logging.debug(f"Session file_headers: {file_headers}")
#     logging.debug(f"Session uploaded_file_path: {uploaded_file_path}")

#     if not uploaded_file_path or not file_headers:
#         flash("Session expired or file not uploaded!")
#         return redirect(url_for('index'))

#     try:
#         # Use pandas to get sheet names
#         excel_file = pd.ExcelFile(uploaded_file_path)
#         sheet_name = excel_file.sheet_names[0]  # Assume the first sheet for simplicity

#         # Create mappings from form data
#         for header in file_headers:
#             mapped_header = request.form.get(f"mapping_{header}")
#             if mapped_header:
#                 mappings.append({
#                     "OG_header": header,
#                     "Mapped_header": mapped_header,
#                     "Sheet_Name": sheet_name
#                 })

#         connection = get_db_connection()
#         with connection.cursor() as cursor:
#             for mapping in mappings:
#                 # Fetch MasterHeader_ID
#                 cursor.execute("SELECT Header_ID FROM Master_Headers WHERE Header_Name = %s", (mapping["Mapped_header"],))
#                 result = cursor.fetchone()
#                 if result:
#                     mapping["MasterHeader_ID"] = result[0]
#                     # Insert into database
#                     cursor.execute(
#                         """
#                         INSERT INTO Mapped_Fields (OG_Header, MasterHeader_ID, Mapped_header, Sheet_Name) 
#                         VALUES (%s, %s, %s, %s)
#                         """,
#                         (mapping["OG_header"], mapping["MasterHeader_ID"], mapping["Mapped_header"], mapping["Sheet_Name"])
#                     )

#             connection.commit()
#             flash("Mappings saved successfully!")

#             # Clear file_headers after saving mappings
#             session.pop('file_headers', None)
#             logging.debug("file_headers cleared after saving mappings.")

#     except Exception as e:
#         logging.error(f"Error saving mappings: {e}")
#         flash(f"Error saving mappings: {e}")
#     finally:
#         connection.close()

#     return redirect(url_for('index'))


# function addHeader(header) {
#     const newHeader = prompt("Enter a new header name:");
#     if (!newHeader || newHeader.trim() === "") {
#         alert("Header name cannot be empty.");
#         return;
#     }

#     fetch('/add_header', {
#         method: 'POST',
#         headers: {
#             'Content-Type': 'application/x-www-form-urlencoded',
#         },
#         body: 'new_header=' + encodeURIComponent(newHeader)
#     })
#     .then(response => response.json())
#     .then(data => {
#         if (data.success) {
#             alert(`Header added: ${data.header}`);
#             fetchAndPopulate(); // Re-populate dropdowns dynamically
#         } else if (data.error) {
#             alert(data.error);
#         }
#     })
#     .catch(error => {
#         console.error("Error:", error);
#         alert("An error occurred while adding the header.");
#     });
# }


# <!DOCTYPE html>
# <html lang="en">
# <head>
#     <meta charset="UTF-8">
#     <meta name="viewport" content="width=device-width, initial-scale=1.0">
#     <title>Mapping Excel Files</title>
#     <link rel="stylesheet" href="{{ url_for('static', filename='css/style.css') }}">
#     <script src="{{ url_for('static', filename='js/script.js') }}" defer></script>
# </head>
# <body>
#     <h1>Excel Header Mapping</h1>

#     {% with messages = get_flashed_messages() %}
#         {% if messages %}
#             <ul class="flashes">
#             {% for message in messages %}
#                 <li>{{ message }}</li>
#             {% endfor %}
#             </ul>
#         {% endif %}
#     {% endwith %}

#     <form action="/" method="post" enctype="multipart/form-data">
#         <label for="excel_file">Excel File:</label>
#         <input id="excel_file" name="excel_file" type="file" accept=".xlsx" required>
#         <button type="submit">Upload</button>
#     </form>

#     <br>

#     {% if file_headers %}
#     <form action="{{ url_for('map_headers') }}" method="post">
#         <div class="file_db_header">
#             <div>File Headers</div>
#             <div>DB Headers</div>
#         </div>
#         {% for header in file_headers %}
#         <div class="header-mapping">
#             <div class="file-header">{{ header }}</div>
#             <div class="db-header">
#                 <select name="mapping_{{ header }}" id="select_{{ header }}">
#                     <option value="">Select a header</option>
#                     {% for db_header in db_headers %}
#                     <option value="{{ db_header }}">{{ db_header }}</option>
#                     {% endfor %}
#                     <option value="">(Ignore)</option>
#                 </select>
#                 <button type="button" onclick="addHeader('{{ header }}')">Add New Header</button>
#             </div>
#         </div>
#         {% endfor %}
#         <button type="submit">Save Mappings</button>
#     </form>
#     {% endif %}
# </body>
# </html>


# @app.route("/add_header", methods=["POST"])
# def add_header():
#     new_header = request.form.get("new_header", "").strip()
#     if not new_header:
#         return jsonify({"error": "Header name is required"}), 400

#     connection = get_db_connection()
#     try:
#         with connection.cursor() as cursor:
#             cursor.execute("SELECT 1 FROM Master_Headers WHERE Header_Name = %s", (new_header,))
#             if cursor.fetchone():
#                 return jsonify({"error": f"Header '{new_header}' already exists"}), 400

#             cursor.execute("INSERT INTO Master_Headers (Header_Name) VALUES (%s)", (new_header,))
#             connection.commit()

#             # Return the newly added header's ID and name
#             cursor.execute("SELECT LAST_INSERT_ID()")
#             header_id = cursor.fetchone()[0]
#             return jsonify({"success": "Header added successfully", "header": new_header, "header_id": header_id})
#     except Exception as e:
#         connection.rollback()
#         logging.error(f"Error adding new header: {e}")
#         return jsonify({"error": f"Error adding header: {str(e)}"}), 500
#     finally:
#         connection.close()
