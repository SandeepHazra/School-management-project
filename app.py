import json
from abc import ABC, abstractmethod
from pathlib import Path
import streamlit as st

# --- Database Initialization ---
DATABASE = "school_data.json"

if "data" not in st.session_state:
    if Path(DATABASE).exists():
        with open(DATABASE, "r") as fs:
            content = fs.read()
            st.session_state.data = json.loads(content) if content else {"Students": [], "Teachers": []}
    else:
        st.session_state.data = {"Students": [], "Teachers": []}


def save():
    with open(DATABASE, "w") as fs:
        json.dump(st.session_state.data, fs, indent=4)


# --- OOP Business Logic Layer ---
class Persons(ABC):
    @abstractmethod
    def get_roles(self):
        pass

    @staticmethod
    def validate_email(email):
        return "@" in email and "." in email


class Students(Persons):
    def get_roles(self):
        return "Student"

    def register(self, name, age, email, roll_no):
        if not Persons.validate_email(email):
            return "error", "Invalid email formatting."

        for i in st.session_state.data["Students"]:
            if i["roll_no"] == roll_no:
                return "warning", f"Student with Roll No '{roll_no}' already exists."

        st.session_state.data["Students"].append(
            {"name": name, "age": age, "email": email, "roll_no": roll_no, "grades": {}}
        )
        save()
        return "success", f"Student '{name}' registered successfully!"

    def add_grade(self, roll_no, subject, marks):
        for i in st.session_state.data["Students"]:
            if i["roll_no"] == roll_no:
                i["grades"][subject] = marks
                save()
                return "success", f"Grade updated successfully for {i['name']} in {subject}!"
        return "error", "Student not found."


class Teachers(Persons):
    def get_roles(self):
        return "Teacher"

    def register(self, name, age, email, emp_id, subject):
        if not Persons.validate_email(email):
            return "error", "Invalid email formatting."

        for i in st.session_state.data["Teachers"]:
            if i["emp_id"] == emp_id:
                return "warning", f"Teacher with Employee ID '{emp_id}' already exists."

        st.session_state.data["Teachers"].append(
            {"name": name, "age": age, "email": email, "emp_id": emp_id, "subject": subject}
        )
        save()
        return "success", f"Teacher '{name}' registered successfully!"


# Instantiate backend handler classes
stud_handler = Students()
tech_handler = Teachers()

# --- Streamlit Presentation Layer ---
st.set_page_config(page_title="School Management Portal", page_icon="🏫", layout="wide")

st.title("🏫 School Management System")
st.markdown("---")

# Navigation Sidebar
st.sidebar.title("Navigation")
choice = st.sidebar.radio(
    "Go To:",
    [
        "Dashboard Overview",
        "Register Student",
        "Register Teacher",
        "Manage Student Grades",
        "View Student Directory",
        "View Teacher Directory",
    ],
)

# ----------------- OPTION: Dashboard Overview -----------------
if choice == "Dashboard Overview":
    st.subheader("System Insights")
    total_students = len(st.session_state.data["Students"])
    total_teachers = len(st.session_state.data["Teachers"])

    col1, col2 = st.columns(2)
    col1.metric(label="Registered Students", value=total_students)
    col2.metric(label="Registered Faculty Members", value=total_teachers)

    st.info("💡 Tip: Use the left sidebar to navigate around structural configurations.")

# ----------------- OPTION: Register Student -----------------
elif choice == "Register Student":
    st.subheader("Add a New Student Account")
    with st.form("student_form", clear_on_submit=True):
        name = st.text_input("Full Name")
        age = st.number_input("Age", min_value=4, max_value=100, step=1)
        email = st.text_input("Email Address")
        roll_no = st.text_input("Roll Number / Student ID")
        submitted = st.form_submit_button("Submit Enrollment")

        if submitted:
            if not (name and email and roll_no):
                st.error("All form fields are mandatory.")
            else:
                status, msg = stud_handler.register(name, age, email, roll_no)
                if status == "success": st.success(msg)
                elif status == "warning": st.warning(msg)
                else: st.error(msg)

# ----------------- OPTION: Register Teacher -----------------
elif choice == "Register Teacher":
    st.subheader("Add a New Faculty Account")
    with st.form("teacher_form", clear_on_submit=True):
        name = st.text_input("Full Name")
        age = st.number_input("Age", min_value=21, max_value=100, step=1)
        email = st.text_input("Email Address")
        emp_id = st.text_input("Employee ID")
        subject = st.text_input("Department Specialty / Primary Subject")
        submitted = st.form_submit_button("Submit Faculty Hiring")

        if submitted:
            if not (name and email and emp_id and subject):
                st.error("All form fields are mandatory.")
            else:
                status, msg = tech_handler.register(name, age, email, emp_id, subject)
                if status == "success": st.success(msg)
                elif status == "warning": st.warning(msg)
                else: st.error(msg)

# ----------------- OPTION: Manage Student Grades -----------------
elif choice == "Manage Student Grades":
    st.subheader("Assign Academic Marks")
    students_list = st.session_state.data["Students"]

    if not students_list:
        st.warning("No students registered yet. Please enroll students first.")
    else:
        # Create a clean dropdown using available students
        student_options = {f"{s['name']} (Roll: {s['roll_no']})": s['roll_no'] for s in students_list}
        selected_student = st.selectbox("Select Student Profile", options=list(student_options.keys()))
        
        with st.form("grades_form", clear_on_submit=True):
            subject = st.text_input("Subject Area")
            marks = st.number_input("Numerical Grade Received", min_value=0.0, max_value=100.0, step=0.5)
            submitted = st.form_submit_button("Record Grade")

            if submitted:
                if not subject:
                    st.error("Please supply a valid subject name.")
                else:
                    target_roll = student_options[selected_student]
                    status, msg = stud_handler.add_grade(target_roll, subject, marks)
                    if status == "success":
                        st.success(msg)
                    else:
                        st.error(msg)

# ----------------- OPTION: View Student Directory -----------------
elif choice == "View Student Directory":
    st.subheader("Student Academic Records")
    students_list = st.session_state.data["Students"]

    if not students_list:
        st.info("The student directory database is currently empty.")
    else:
        student_options = {f"{s['name']} (Roll: {s['roll_no']})": s for s in students_list}
        selected_student = st.selectbox("Select Profile to View Details", options=list(student_options.keys()))
        
        student_data = student_options[selected_student]
        grades = student_data["grades"]
        avg = sum(grades.values()) / len(grades) if grades else 0.0

        col1, col2 = st.columns(2)
        with col1:
            st.markdown(f"**Name:** {student_data['name']}")
            st.markdown(f"**Roll Number:** {student_data['roll_no']}")
            st.markdown(f"**Age / Email:** {student_data['age']} | {student_data['email']}")
        with col2:
            st.metric(label="Calculated GPA Average", value=f"{avg:.2f} / 100")
        
        st.markdown("#### Subject Report Breakdown")
        if grades:
            st.json(grades)  # Renders clean dictionary structure cleanly
        else:
            st.caption("No transcript data on file yet.")

# ----------------- OPTION: View Teacher Directory -----------------
elif choice == "View Teacher Directory":
    st.subheader("Faculty Directory")
    teachers_list = st.session_state.data["Teachers"]

    if not teachers_list:
        st.info("The faculty directory database is currently empty.")
    else:
        teacher_options = {f"{t['name']} (ID: {t['emp_id']})": t for t in teachers_list}
        selected_teacher = st.selectbox("Select Profile to View Details", options=list(teacher_options.keys()))
        
        teacher_data = teacher_options[selected_teacher]
        
        st.markdown(f"### Profile Card: {teacher_data['name']}")
        st.markdown(f"- **Employee Identification ID:** {teacher_data['emp_id']}")
        st.markdown(f"- **Department Subject:** `{teacher_data['subject']}`")
        st.markdown(f"- **Age / Registration Email:** {teacher_data['age']} years old | {teacher_data['email']}")