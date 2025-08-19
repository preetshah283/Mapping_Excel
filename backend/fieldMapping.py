import pandas as pd
import os
from dotenv import load_dotenv
import mysql.connector
import logging
from rapidfuzz import process, fuzz

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")

# Get file and database credentials
excel_file = 'C:\python\Technowire Projects\Mapping\Excel sheets\Student_Classrooms.xlsx'
db_host = os.getenv('DB_host', 'localhost')
db_user = os.getenv('DB_user')
db_password = os.getenv('DB_password')
db_name = os.getenv('DB_name', 'classroom_details')

# Check if the file exists
if not excel_file or not os.path.isfile(excel_file):
    logging.error("Excel file not found.")
    exit()

# Database connection function
def get_db_connection():
    try:
        connection = mysql.connector.connect(
            host=db_host,
            user=db_user,
            password=db_password,
            database=db_name
        )
        return connection
    except mysql.connector.Error as err:
        logging.error(f"Database connection failed: {err}")
        exit()

# Fetch master header ID


def ensure_master_header_exists(header_name, connection):
    try:
        with connection.cursor() as cursor:
            # Fetch all existing master headers from the database
            cursor.execute("SELECT Header_Name FROM Master_Headers")
            master_headers = [row[0] for row in cursor.fetchall()]

            # Use fuzzy matching to find the best match for the given header_name
            best_match = None
            if master_headers:
                best_match, similarity = process.extractOne(
                    header_name, master_headers, scorer=fuzz.token_sort_ratio
                )

                # Consider it a match only if the similarity exceeds a threshold (e.g., 80%)
                if similarity < 80:
                    best_match = None

            # Use the best match if found, otherwise use the original header_name
            header_to_check = best_match if best_match else header_name

            # Check if the header exists in the database
            sql = "SELECT Header_ID FROM Master_Headers WHERE LOWER(Header_Name) = LOWER(%s)"
            cursor.execute(sql, (header_to_check,))
            result = cursor.fetchone()
            if result:
                return result[0]
            else:
                # Insert the header if it doesn't exist
                sql = "INSERT INTO Master_Headers (Header_Name) VALUES (%s)"
                cursor.execute(sql, (header_to_check,))
                connection.commit()
                return cursor.lastrowid  # Return the newly inserted ID
    except Exception as e:
        logging.error(f"Error ensuring master header: {e}")
        return None

# Fetch mappings from the database
def get_mappings_from_db(connection,sheet_name = None):
    try:
        with connection.cursor() as cursor:
            sql = """
                SELECT mf.OG_Header, mh.Header_Name
                FROM Mapped_Fields mf
                JOIN Master_Headers mh ON mf.MasterHeader_ID = mh.Header_ID
            """
            if sheet_name:
                sql += " WHERE mf.Sheet_name = %s"
                cursor.execute(sql,(sheet_name,))
            else:
                cursor.execute(sql)
            return dict(cursor.fetchall())
    except Exception as e:
        logging.error(f"Error fetching mappings from database: {e}")
        return {}

# Save mappings to the database
def save_mappings_to_db(sheet_name, headers, connection):
    try:
        with connection.cursor() as cursor:
            cursor.execute("DELETE FROM Mapped_Fields WHERE Sheet_name = %s", (sheet_name,))
            for header in headers:
                master_header_id = ensure_master_header_exists(header, connection)
                if master_header_id:
                    sql = "INSERT INTO Mapped_Fields (Sheet_name, OG_Header, MasterHeader_ID) VALUES (%s, %s, %s)"
                    val = (sheet_name, header, master_header_id)
                    cursor.execute(sql, val)
                    # Log the mapping
                    logging.info(f"Mapped '{header}' to master header ID {master_header_id}.")
            connection.commit()
            logging.info(f"Mappings saved for sheet '{sheet_name}'.")
    except Exception as e:
        logging.error(f"Error saving mappings: {e}")


# Process all sheets in the workbook
def process_workbook(file_path):
    connection = get_db_connection()
    all_data = []

    try:
        excel_data = pd.ExcelFile(file_path)
        for sheet_name in excel_data.sheet_names:
            logging.info(f"Processing sheet: {sheet_name}")
            df = pd.read_excel(file_path, sheet_name=sheet_name)
            headers = df.columns.tolist()
            print(headers)
            save_mappings_to_db(sheet_name, headers, connection)  # Save mappings for current sheet
            all_data.append(df)
    except Exception as e:
        logging.error(f"Error processing workbook: {e}")
    finally:
        connection.close()

    combined_df = pd.concat(all_data, ignore_index=True, sort=False) #sort = False is very important here.
    logging.info("Workbook processing completed.")
    return combined_df

# Main execution
if __name__ == "__main__":
    combined_data = process_workbook(excel_file)
    print(combined_data)
