import streamlit as st
import os
from datetime import date, timedelta


from backend import login_manufacturer, register_product, verify_product, register_manufacturer
from anomaly_detection import detect_anomalies
from graph_analysis import analyze_product_network


# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="ChainGuard",
    page_icon="🛡️",
    layout="wide"
)
# ==========================================
# CUSTOM UI DESIGN
# ==========================================

st.markdown("""
<style>

.stApp {
    background: linear-gradient(135deg, #0B1120, #101C32);
    color: #F1F5F9;
}

[data-testid="stSidebar"] {
    background: #111D30;
    border-right: 1px solid #263B55;
}

[data-testid="stSidebar"] h1 {
    color: #22D3EE;
}

h1, h2, h3 {
    color: #E2F3FF;
    font-weight: 700;
}

p, label {
    color: #CBD5E1;
}

.stButton > button {
    background: linear-gradient(90deg, #0891B2, #2563EB);
    color: white;
    border: none;
    border-radius: 10px;
    padding: 10px 22px;
    font-weight: 600;
    transition: 0.3s;
}

.stButton > button:hover {
    background: linear-gradient(90deg, #06B6D4, #3B82F6);
    transform: translateY(-2px);
}

div[data-testid="stForm"] {
    background: #17263D;
    padding: 25px;
    border: 1px solid #29415E;
    border-radius: 15px;
}

div[data-testid="stAlert"] {
    border-radius: 12px;
}

hr {
    border-color: #29415E;
}

</style>
""", unsafe_allow_html=True)

# ==========================================
# SIDEBAR
# ==========================================

st.sidebar.title("🛡️ ChainGuard")
st.sidebar.write("Product Verification System")
st.sidebar.divider()

page = st.sidebar.radio(
    "Navigation",
    [
        "Home",
        "Login",
        "Manufacturer Registration",
        "Product Registration",
        "Product Verification",
        
        "AI Security Analytics"
    ]
)


# ==========================================
# HOME PAGE
# =======================================

if page == "Home":

    st.markdown("""
    <div style="
        background: linear-gradient(120deg, #241B38, #831B59);
        padding: 35px;
        border-radius: 18px;
        border: 1px solid #F472B6;
        margin-bottom: 25px;
    ">
        <h1 style="color:white; font-size:38px;">
            🛡️ Welcome to ChainGuard
        </h1>
        <h3 style="color:#F9A8D4;">
            Smart Product Authentication System
        </h3>
        <p style="color:#E0F2FE; font-size:17px;">
            Secure. Transparent. Trusted.
            Verify product authenticity using Blockchain
            Technology and QR Codes.
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.subheader("Explore ChainGuard")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown("""
        <div style="background:#172F49; padding:22px;
        border-radius:14px; border:1px solid #BE4B87;
        min-height:150px;">
        <h2>🏭</h2>
        <h4 style="color:#F9A8D4; font -size:17px;">Manufacturer</h4>
        <p>Register your company securely.</p>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown("""
        <div style="background:#172F49; padding:22px;
        border-radius:14px; border:1px solid #BE4B87;
        min-height:150px;">
        <h2>📦</h2>
        <h4 style="color:#F9A8D4; font -size:17px;">Product Registration</h4>
        <p>Register products and generate QR codes.</p>
        </div>
        """, unsafe_allow_html=True)

    with col3:
        st.markdown("""
        <div style="background:#172F49; padding:22px;
        border-radius:14px; border:1px solid #BE4B87;
        min-height:150px;">
        <h2>🔍</h2>
        <h4 style="color:#F9A8D4; font-size:17px;">Product Verification</h4>
        <p>Check product authenticity securely.</p>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    st.markdown("""
    <div style="
        background:#102B35;
        border-left:5px solid #F472B6;
        padding:20px;
        border-radius:10px;
    ">
        <h3 style="color:#F9A8D4;">
            🔐 Why ChainGuard?
        </h3>
        <p style="color:#E2E8F0;">
            Blockchain-backed product verification provides
            transparency, security and trust.
            Our system helps consumers check product authenticity
            through unique product identification and QR codes.
        </p>
    </div>
    """, unsafe_allow_html=True)



# ==========================================
# LOGIN PAGE
# ==========================================

elif page == "Login":

    if "manufacturer" in st.session_state:

        manufacturer = st.session_state["manufacturer"]

        st.title("Manufacturer Dashboard")

        st.success("Welcome, " + manufacturer["company_name"])

        st.write("You are successfully logged in!")

        st.subheader("Dashboard Overview")

        col1, col2 = st.columns(2)

        with col1:
            st.info("📦 Product Registration")

        with col2:
            st.info("📊 Product History")

        if st.button("Logout"):

            del st.session_state["manufacturer"]

            st.rerun()

    else:

        st.title("Manufacturer Login")

        with st.form("login_form"):

            email = st.text_input("Email Address")

            password = st.text_input(
                "Password",
                type="password"
            )

            login_button = st.form_submit_button("Login")

            if login_button:

                if email and password:

                    result = login_manufacturer(email, password)

                    if result["success"]:

                        st.session_state["manufacturer"] = result

                        st.success(result["message"])

                        st.rerun()

                    else:

                        st.error(result["message"])

                else:

                    st.warning("Please enter email and password.")


# ==========================================
# PRODUCT REGISTRATION PAGE
# ==========================================

elif page == "Product Registration":

    st.title("📦 Product Registration")

    if "manufacturer" not in st.session_state:

        st.warning("Please login first to register products.")

    else:

        manufacturer = st.session_state["manufacturer"]

        st.write("Manufacturer:", manufacturer["company_name"])

        st.divider()

        with st.form("product_registration_form"):

            product_name = st.text_input("Product Name")

            brand = st.text_input("Brand Name")

            manufacturing_date = st.date_input(
                "Manufacturing Date",
                value=date.today()
            )

            expiry_date = st.date_input(
                "Expiry Date",
                value=date.today() + timedelta(days=365)
            )

            submit = st.form_submit_button("Register Product")

        if submit:

            if product_name and brand:

                result = register_product(
                    manufacturer["email"],
                    product_name,
                    brand,
                    manufacturing_date.isoformat(),
                    expiry_date.isoformat()
                )

                if "successfully" in result.lower():

                    st.success(result)

                    st.subheader("Your Product QR Code")

                    
                    product_id = result.split("Product ID:")[-1].split(",")[0].strip()

                    qr_path = os.path.join(
                        "qr_codes",
                        f"{product_id}.png"
                    )

                    if os.path.exists(qr_path):

                        st.image(
                            qr_path,
                            caption=f"QR Code: {product_id}",
                            width=250
                        )

                        with open(qr_path, "rb") as file:

                            st.download_button(
                                label="Download QR Code",
                                data=file,
                                file_name=f"{product_id}.png",
                                mime="image/png"
                            )

                    else:

                        st.warning("QR Code file not found.")

                else:

                    st.error(result)

            else:

                st.warning("Please fill all required fields.")


# ==========================================
# MANUFACTURER REGISTRATION PAGE
# ==========================================

elif page == "Manufacturer Registration":

    st.title("🏭 Manufacturer Registration")

    st.write("Register your company with ChainGuard.")

    with st.form("manufacturer_registration_form"):

        company_name = st.text_input("Company Name")

        email = st.text_input("Email Address")

        password = st.text_input(
            "Password",
            type="password"
        )

        address = st.text_area("Company Address")

        submit = st.form_submit_button("Register")

        if submit:

            result = register_manufacturer(
                company_name,
                email,
                password,
                address
            )

            if "successfully" in result.lower():

                st.success(result)

                st.info(
                    "Your registration is submitted. "
                    "Wait for admin approval before logging in."
                )

            else:

                st.error(result)
# ==========================================
# PRODUCT VERIFICATION PAGE
# ==========================================

elif page == "Product Verification":

    st.title("🔍 Product Verification")

    st.write(
        "Verify whether a product is registered in ChainGuard."
    )

    with st.form("verification_form"):

        product_id = st.text_input("Enter Product ID")

        verify_button = st.form_submit_button("Verify Product")

        if verify_button:

            if product_id:

                result = verify_product(product_id.strip())

                if isinstance(result, dict):

                    st.success("Product Found in ChainGuard!")

                    st.subheader("Product Details")

                    for key, value in result.items():

                        st.write(f"**{key}:** {value}")

                    if result["Verification Result"] == "Verified":

                        st.success("✅ Product Verified!")

                    elif result["Verification Result"] == "Expired":

                        st.warning("⚠️ Product Expired!")

                    else:

                        st.error("❌ Product Inactive!")

                else:

                    st.error(result)

            else:

                st.warning("Please enter a Product ID.")


# ==========================================
# AI SECURITY ANALYTICS PAGE
# ==========================================

elif page == "AI Security Analytics":

    st.title("🤖 AI Security Analytics")

    st.write(
        "Monitor suspicious scan patterns using Machine Learning "
        "and analyze product-manufacturer relationships."
    )

    st.divider()

    # ======================================
    # ML ANOMALY DETECTION
    # ======================================

    st.subheader("🔍 ML-Based Anomaly Detection")

    anomaly_data = detect_anomalies()

    st.info(
        "Experimental ML indicators based on available scan history. "
        "These are not definitive counterfeit verdicts."
    )

    st.write(anomaly_data["message"])

    if anomaly_data["results"]:

        import pandas as pd

        anomaly_df = pd.DataFrame(anomaly_data["results"])

        anomaly_df["scan_time"] = anomaly_df["scan_time"].astype(str)

        st.dataframe(anomaly_df, use_container_width=True)

        anomaly_count = sum(
            1 for item in anomaly_data["results"]
            if item["Detection Status"] == "Anomaly"
        )

        st.metric("Detected Anomalies", anomaly_count)

    else:

        st.warning("Not enough scan data available.")

    st.divider()

    # ======================================
    # GRAPH ANALYSIS
    # ======================================

    st.subheader("🕸️ Product Network Analysis")

    graph_data = analyze_product_network()

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Total Manufacturers",
        graph_data["Total Manufacturers"]
    )

    col2.metric(
        "Total Products",
        graph_data["Total Products"]
    )

    col3.metric(
        "Total Relationships",
        graph_data["Total Relationships"]
    )

    st.subheader("Product Scan Activity")

    st.dataframe(
        graph_data["Product Scan Activity"],
        use_container_width=True
    )