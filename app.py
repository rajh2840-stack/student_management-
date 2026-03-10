import streamlit as st
import pandas as pd
import os
from PIL import Image
import base64

# Set page configuration
st.set_page_config(
    page_title="Student Management System",
    page_icon="🎓",
    layout="wide",
)

# Constants
DATA_FILE = "students.csv"
ATTENDANCE_FILE = "attendance.csv"
IMAGE_DIR = "student_images"

# Ensure data storage exists
if not os.path.exists(IMAGE_DIR):
    os.makedirs(IMAGE_DIR)

if not os.path.exists(DATA_FILE):
    df = pd.DataFrame(columns=["Student ID", "Name", "Class", "Course", "Age", "Image Path"])
    df.to_csv(DATA_FILE, index=False)

if not os.path.exists(ATTENDANCE_FILE):
    df_att = pd.DataFrame(columns=["Student ID", "Name", "Date", "Status"])
    df_att.to_csv(ATTENDANCE_FILE, index=False)

def load_data():
    return pd.read_csv(DATA_FILE)

def load_attendance():
    return pd.read_csv(ATTENDANCE_FILE)

def save_data(df):
    df.to_csv(DATA_FILE, index=False)

def save_attendance(df):
    df.to_csv(ATTENDANCE_FILE, index=False)

def get_base64_bin(path):
    with open(path, "rb") as bin_file:
        data = bin_file.read()
    return base64.b64encode(data).decode()

# Sidebar Navigation
st.sidebar.title("🎓 Student Portal")
menu = st.sidebar.radio("Navigate", ["📊 Dashboard", "📅 Attendance", "➕ Add Student", "👥 View Students"])

# Top Logo and Company Name (Centered)
st.markdown("<div style='text-align: center; padding: 10px;'>", unsafe_allow_html=True)
# Official Appwars Technologies video logo provided by user
video_path = "assets/live_wallpaper/Image_To_Live_Wallpaper_Conversion.mp4"
col1, col2, col3 = st.columns([1, 2, 1])
with col2:
    if os.path.exists(video_path):
        video_base64 = get_base64_bin(video_path)
        video_html = f"""
            <video width="100%" autoplay="true" loop="true" muted="true" style="pointer-events: none; border-radius: 10px;">
                <source src="data:video/mp4;base64,{video_base64}" type="video/mp4">
            </video>
        """
        st.markdown(video_html, unsafe_allow_html=True)
    else:
        st.markdown("<h1 style='font-size: 50px;'>🎓</h1>", unsafe_allow_html=True)

st.markdown("<h1 style='color: #1E3A8A; margin-top: -10px; font-family: sans-serif;'>Appwars Technologies</h1>", unsafe_allow_html=True)
st.markdown("<p style='font-style: italic; color: #555;'>Empowering Your Career Growth</p>", unsafe_allow_html=True)
st.markdown("</div>", unsafe_allow_html=True)
st.markdown("---")

# CSS for styling
st.markdown("""
    <style>
    .main {
        background-color: #f0f2f6;
    }
    .stButton>button {
        width: 100%;
        border-radius: 5px;
        height: 3em;
        background-color: #4CAF50;
        color: white;
    }
    .student-card {
        padding: 20px;
        border-radius: 10px;
        background-color: white;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        margin-bottom: 20px;
    }
    </style>
""", unsafe_allow_html=True)

if menu == "📊 Dashboard":
    st.title("📊 Dashboard")
    df = load_data()
    df_att = load_attendance()
    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Total Students", len(df))
    with col2:
        st.metric("Total Courses", df["Course"].nunique() if not df.empty else 0)
    with col3:
        st.metric("Average Age", round(df["Age"].mean(), 1) if not df.empty else 0)
    with col4:
        if not df_att.empty:
            attendance_rate = (df_att["Status"] == "Present").sum() / len(df_att) * 100
            st.metric("Attendance Rate", f"{round(attendance_rate, 1)}%")
        else:
            st.metric("Attendance Rate", "0%")

    col_graph1, col_graph2 = st.columns(2)
    
    with col_graph1:
        if not df.empty:
            st.subheader("Student Distribution by Course")
            course_counts = df["Course"].value_counts()
            st.bar_chart(course_counts)
        else:
            st.info("No student data available.")

    with col_graph2:
        if not df_att.empty:
            st.subheader("Daily Attendance Trends")
            df_att["Date"] = pd.to_datetime(df_att["Date"])
            daily_att = df_att[df_att["Status"] == "Present"].groupby("Date").size() / df_att.groupby("Date").size() * 100
            st.line_chart(daily_att)
        else:
            st.info("No attendance data available.")

elif menu == "📅 Attendance":
    st.title("📅 Student Attendance")
    df = load_data()
    df_att = load_attendance()
    
    if df.empty:
        st.warning("No students available to mark attendance. Please add students first.")
    else:
        # Date selection
        att_date = st.date_input("Select Date", value=pd.to_datetime("today"))
        att_date_str = att_date.strftime("%Y-%m-%d")
        
        st.subheader(f"Mark Attendance for {att_date_str}")
        
        # Check if attendance already marked for this date
        existing_att = df_att[df_att["Date"] == att_date_str]
        
        # Form for attendance
        with st.form("attendance_form"):
            attendance_list = []
            
            # Header
            cols = st.columns([1, 2, 1, 1])
            cols[0].markdown("**ID**")
            cols[1].markdown("**Name**")
            cols[2].markdown("**Status**")
            
            for index, row in df.iterrows():
                cols = st.columns([1, 2, 1, 1])
                cols[0].write(row["Student ID"])
                cols[1].write(row["Name"])
                
                # Default status if already marked
                default_idx = 0 # Present
                if not existing_att.empty and row["Student ID"] in existing_att["Student ID"].values:
                    status = existing_att[existing_att["Student ID"] == row["Student ID"]]["Status"].iloc[0]
                    default_idx = 0 if status == "Present" else 1
                
                status = cols[2].radio("", ["Present", "Absent"], index=default_idx, key=f"att_{row['Student ID']}_{att_date_str}")
                attendance_list.append({
                    "Student ID": row["Student ID"],
                    "Name": row["Name"],
                    "Date": att_date_str,
                    "Status": status
                })
            
            submitted = st.form_submit_button("Save Attendance")
            
            if submitted:
                # Remove existing attendance for this date if any
                df_att = df_att[df_att["Date"] != att_date_str]
                # Add new attendance
                df_att = pd.concat([df_att, pd.DataFrame(attendance_list)], ignore_index=True)
                save_attendance(df_att)
                st.success(f"Attendance for {att_date_str} saved successfully!")
                st.rerun()

    # View Attendance History
    if not df_att.empty:
        st.markdown("---")
        st.subheader("Attendance History")
        st.dataframe(df_att, use_container_width=True)

elif menu == "➕ Add Student":
    st.title("➕ Add New Student")
    
    with st.form("student_form", clear_on_submit=True):
        col1, col2 = st.columns(2)
        
        with col1:
            student_id = st.text_input("Student ID", placeholder="e.g., S101")
            name = st.text_input("Student Name", placeholder="e.g., John Doe")
            student_class = st.text_input("Class", placeholder="e.g., 10th Grade")
            
        with col2:
            course = st.selectbox("Course", ["Science", "Arts", "Commerce", "Engineering", "Medical", "Law"])
            age = st.number_input("Age", min_value=5, max_value=100, value=18)
            uploaded_file = st.file_uploader("Upload Profile Picture", type=["jpg", "jpeg", "png"])
            
        submitted = st.form_submit_button("Submit Details")
        
        if submitted:
            if student_id and name and student_class and course and uploaded_file:
                df = load_data()
                
                # Check if ID already exists
                if student_id in df["Student ID"].values:
                    st.error(f"Student ID {student_id} already exists!")
                else:
                    # Save Image
                    img_path = os.path.join(IMAGE_DIR, f"{student_id}_{uploaded_file.name}")
                    with open(img_path, "wb") as f:
                        f.write(uploaded_file.getbuffer())
                    
                    # Add to DataFrame
                    new_student = {
                        "Student ID": student_id,
                        "Name": name,
                        "Class": student_class,
                        "Course": course,
                        "Age": age,
                        "Image Path": img_path
                    }
                    df = pd.concat([df, pd.DataFrame([new_student])], ignore_index=True)
                    save_data(df)
                    st.success(f"Student {name} added successfully!")
            else:
                st.warning("Please fill all the fields and upload a picture.")

elif menu == "👥 View Students":
    st.title("👥 Student Directory")
    df = load_data()
    
    if df.empty:
        st.info("No student records found.")
    else:
        # Search filter
        search_query = st.text_input("🔍 Search by Name or ID", "")
        if search_query:
            df = df[df["Name"].str.contains(search_query, case=False) | df["Student ID"].str.contains(search_query, case=False)]

        # Display Students in a Grid
        cols_per_row = 3
        rows = (len(df) + cols_per_row - 1) // cols_per_row
        
        for i in range(rows):
            cols = st.columns(cols_per_row)
            for j in range(cols_per_row):
                index = i * cols_per_row + j
                if index < len(df):
                    student = df.iloc[index]
                    with cols[j]:
                        st.markdown(f"""
                            <div class="student-card">
                                <h3 style="margin-top: 0;">{student['Name']}</h3>
                                <p><strong>ID:</strong> {student['Student ID']}</p>
                                <p><strong>Class:</strong> {student['Class']}</p>
                                <p><strong>Course:</strong> {student['Course']}</p>
                                <p><strong>Age:</strong> {student['Age']}</p>
                            </div>
                        """, unsafe_allow_html=True)
                        try:
                            image = Image.open(student['Image Path'])
                            st.image(image, use_container_width=True)
                        except Exception as e:
                            st.error("Image not found")
                        
                        if st.button(f"Delete {student['Student ID']}", key=f"del_{student['Student ID']}"):
                            df = df.drop(index)
                            if os.path.exists(student['Image Path']):
                                os.remove(student['Image Path'])
                            save_data(df)
                            st.rerun()

# Footer
st.sidebar.markdown("---")
st.sidebar.info("Built with ❤️ using Streamlit")
