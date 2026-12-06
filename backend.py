import sqlite3
import bcrypt
import uuid
import qrcode
import cv2
import os

from datetime import date
from blockchain import (
    register_product_on_blockchain,
    verify_product_on_blockchain
)


# ==========================================
# DATABASE CONNECTION
# ==========================================

def get_connection():
    connection = sqlite3.connect("chainguard.db")
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


# ==========================================
# SCAN HISTORY
# ==========================================

def create_scan_history_table():
    connection = get_connection()

    try:
        connection.execute("""
        CREATE TABLE IF NOT EXISTS Scan_History (
            scan_id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_id TEXT NOT NULL,
            scan_time TEXT DEFAULT CURRENT_TIMESTAMP,
            scan_result TEXT NOT NULL
        )
        """)
        connection.commit()

    finally:
        connection.close()


def record_scan(product_id, scan_result):
    connection = get_connection()

    try:
        connection.execute("""
        INSERT INTO Scan_History (product_id, scan_result)
        VALUES (?, ?)
        """, (product_id, scan_result))

        connection.commit()

    finally:
        connection.close()


# ==========================================
# GET MANUFACTURER SCAN HISTORY
# ==========================================

def get_manufacturer_scan_history(manufacturer_id, limit=10):
    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
        SELECT
            Scan_History.product_id,
            Products.product_name,
            Scan_History.scan_time,
            Scan_History.scan_result
        FROM Scan_History
        JOIN Products
        ON Scan_History.product_id = Products.product_id
        WHERE Products.manufacturer_id = ?
        ORDER BY Scan_History.scan_time DESC
        LIMIT ?
        """, (manufacturer_id, limit))

        scans = cursor.fetchall()
        scan_history = []

        for scan in scans:
            scan_history.append({
                "Product ID": scan[0],
                "Product Name": scan[1],
                "Scan Time": scan[2],
                "Scan Result": scan[3]
            })

        return scan_history

    finally:
        connection.close()


# ==========================================
# PASSWORD HASHING
# ==========================================

def hash_password(password):
    password_bytes = password.encode("utf-8")

    hashed_password = bcrypt.hashpw(
        password_bytes,
        bcrypt.gensalt()
    )

    return hashed_password.decode("utf-8")


# ==========================================
# MANUFACTURER REGISTRATION
# ==========================================

def register_manufacturer(company_name, email, password, address):
    if not company_name or not email or not password:
        return "Please fill all required fields."

    password_hash = hash_password(password)
    connection = get_connection()

    try:
        connection.execute("""
        INSERT INTO Manufacturers
        (company_name, email, password_hash, address)
        VALUES (?, ?, ?, ?)
        """, (
            company_name,
            email,
            password_hash,
            address
        ))

        connection.commit()
        return "Manufacturer registered successfully!"

    except sqlite3.IntegrityError:
        connection.rollback()
        return "Email already registered or invalid data."

    finally:
        connection.close()


# ==========================================
# MANUFACTURER LOGIN
# ==========================================

def login_manufacturer(email, password):
    if not email or not password:
        return {
            "success": False,
            "message": "Please enter email and password."
        }

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
        SELECT manufacturer_id, company_name, password_hash, status
        FROM Manufacturers
        WHERE email = ?
        """, (email,))

        manufacturer = cursor.fetchone()

        if manufacturer is None:
            return {
                "success": False,
                "message": "Invalid email or password."
            }

        company_name = manufacturer[1]
        stored_hash = manufacturer[2]
        status = manufacturer[3]

        password_bytes = password.encode("utf-8")
        hashed_bytes = stored_hash.encode("utf-8")

        if not bcrypt.checkpw(password_bytes, hashed_bytes):
            return {
                "success": False,
                "message": "Invalid email or password."
            }

        if status != "Approved":
            return {
                "success": False,
                "message": "Your account is pending approval."
            }

        return {
            "success": True,
            "manufacturer_id": manufacturer[0],
            "company_name": company_name,
            "email": email,
            "message": "Login successful!"
        }

    finally:
        connection.close()


# ==========================================
# ADMIN APPROVAL
# ==========================================

def approve_manufacturer(email):
    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
        UPDATE Manufacturers
        SET status = 'Approved'
        WHERE email = ? AND status = 'Pending'
        """, (email,))

        connection.commit()

        if cursor.rowcount == 0:
            return "Manufacturer not found or already approved."

        return "Manufacturer approved successfully!"

    finally:
        connection.close()


# ==========================================
# GENERATE UNIQUE PRODUCT ID
# ==========================================

def generate_product_id():
    unique_id = uuid.uuid4().hex[:10].upper()
    return "CG-" + unique_id


# ==========================================
# QR CODE GENERATION
# ==========================================

def generate_qr_code(product_id):
    os.makedirs("qr_codes", exist_ok=True)

    qr = qrcode.make(product_id)

    file_name = os.path.join(
        "qr_codes",
        f"{product_id}.png"
    )

    qr.save(file_name)
    return file_name


# ==========================================
# PRODUCT REGISTRATION
# ==========================================

def register_product(
    manufacturer_email,
    product_name,
    brand,
    manufacturing_date,
    expiry_date
):
    if not all([
        manufacturer_email,
        product_name,
        brand,
        manufacturing_date,
        expiry_date
    ]):
        return "Please fill all required fields."

    # Date validation
    try:
        mfg_date = date.fromisoformat(manufacturing_date)
        exp_date = date.fromisoformat(expiry_date)

        if mfg_date > date.today():
            return "Manufacturing date cannot be in the future."

        if exp_date <= mfg_date:
            return "Expiry date must be after manufacturing date."

    except ValueError:
        return "Invalid date format. Use YYYY-MM-DD."

    connection = get_connection()

    try:
        cursor = connection.cursor()

        # Check manufacturer approval
        cursor.execute("""
        SELECT manufacturer_id
        FROM Manufacturers
        WHERE email = ? AND status = 'Approved'
        """, (manufacturer_email,))

        manufacturer = cursor.fetchone()

        if manufacturer is None:
            return "Manufacturer not found or not approved."

        manufacturer_id = manufacturer[0]

        # Generate Product ID
        product_id = generate_product_id()

        # Insert product into database
        cursor.execute("""
        INSERT INTO Products
        (product_id, product_name, brand, manufacturer_id,
         manufacturing_date, expiry_date)
        VALUES (?, ?, ?, ?, ?, ?)
        """, (
            product_id,
            product_name,
            brand,
            manufacturer_id,
            manufacturing_date,
            expiry_date
        ))

        # Register product on blockchain
        blockchain_result = register_product_on_blockchain(
            product_id,
            product_name,
            brand
        )

        if not blockchain_result["success"]:
            connection.rollback()
            return "Blockchain registration failed."

        # Commit database transaction
        connection.commit()

        # Generate QR code
        qr_file = generate_qr_code(product_id)

        return (
            f"Product registered successfully! "
            f"Product ID: {product_id}, "
            f"QR Code: {qr_file}, "
            f"Blockchain Block: {blockchain_result['block_number']}"
        )

    except sqlite3.IntegrityError:
        connection.rollback()
        return "Product registration failed."

    finally:
        connection.close()


# ==========================================
# GET MANUFACTURER PRODUCTS
# ==========================================

def get_manufacturer_products(manufacturer_id):
    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
        SELECT
            product_id,
            product_name,
            brand,
            manufacturing_date,
            expiry_date,
            status
        FROM Products
        WHERE manufacturer_id = ?
        """, (manufacturer_id,))

        products = cursor.fetchall()
        product_list = []

        for product in products:
            product_list.append({
                "Product ID": product[0],
                "Product Name": product[1],
                "Brand": product[2],
                "Manufacturing Date": product[3],
                "Expiry Date": product[4],
                "Status": product[5]
            })

        return product_list

    finally:
        connection.close()


# ==========================================
# GET MANUFACTURER PRODUCT COUNT
# ==========================================

def get_manufacturer_product_count(manufacturer_id):
    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
        SELECT COUNT(*)
        FROM Products
        WHERE manufacturer_id = ?
        """, (manufacturer_id,))

        count = cursor.fetchone()[0]
        return count

    finally:
        connection.close()


# ==========================================
# QR CODE SCANNING
# ==========================================

def scan_qr_code(image_path):
    detector = cv2.QRCodeDetector()
    image = cv2.imread(image_path)

    if image is None:
        return "QR image not found."

    data, points, _ = detector.detectAndDecode(image)

    if data:
        return data

    return "No QR Code detected."


# ==========================================
# PRODUCT VERIFICATION
# ==========================================

def verify_product(product_id):
    connection = get_connection()

    try:
        cursor = connection.cursor()

        # Fetch product details
        cursor.execute("""
        SELECT
            Products.product_id,
            Products.product_name,
            Products.brand,
            Manufacturers.company_name,
            Products.manufacturing_date,
            Products.expiry_date,
            Products.status
        FROM Products
        INNER JOIN Manufacturers
        ON Products.manufacturer_id = Manufacturers.manufacturer_id
        WHERE Products.product_id = ?
        """, (product_id,))

        product_data = cursor.fetchone()

        # Product not found
        if product_data is None:
            cursor.execute("""
            INSERT INTO Scan_History (product_id, scan_result)
            VALUES (?, ?)
            """, (product_id, "Not Registered"))

            connection.commit()
            return "Product Not Registered in ChainGuard."

        product = {
            "Product ID": product_data[0],
            "Product Name": product_data[1],
            "Brand": product_data[2],
            "Manufacturer": product_data[3],
            "Manufacturing Date": product_data[4],
            "Expiry Date": product_data[5],
            "Status": product_data[6]
        }

        # Check product status
        if product["Status"].lower() != "active":
            product["Blockchain Verification"] = "Not Checked"
            product["Verification Result"] = "Inactive"

        else:
            # Verify on blockchain
            blockchain_result = verify_product_on_blockchain(product_id)

            if not blockchain_result["exists"]:
                product["Blockchain Verification"] = "Failed"
                product["Verification Result"] = "Unverified"

            elif (
                blockchain_result["product_name"] != product["Product Name"]
                or blockchain_result["brand"] != product["Brand"]
            ):
                product["Blockchain Verification"] = "Data Mismatch"
                product["Verification Result"] = "Suspicious"

            else:
                product["Blockchain Verification"] = "Verified"

                expiry_date = date.fromisoformat(product["Expiry Date"])

                if expiry_date < date.today():
                    product["Verification Result"] = "Expired"
                else:
                    product["Verification Result"] = "Verified"

        # Save every verification attempt
        cursor.execute("""
        INSERT INTO Scan_History (product_id, scan_result)
        VALUES (?, ?)
        """, (product_id, product["Verification Result"]))

        connection.commit()

        return product

    finally:
        connection.close()