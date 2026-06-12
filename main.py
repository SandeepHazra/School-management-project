import json
from abc import ABC,abstractmethod
from pathlib import Path

database = "school_data.json"
data = {"Students": [], "Teachers": []}

if Path(database).exists():
    with open(database,"r") as fs:
        content = fs.read()
        if content:
            data = json.loads(content)

def save():
    with open(database,"w") as fs:
        json.dump(data,fs,indent=4)            


class Persons(ABC):

    @abstractmethod
    def get_roles(self):
        pass
    
    @abstractmethod
    def register(self):
        pass

    @abstractmethod
    def show_details(self):
        pass

    @staticmethod
    def validate_email(email):
        if "@" in email and "." in email:
            return True
        else:
            return False
        
class Students(Persons):
    def get_roles(self):
        return "Student"

    def register(self):
        name = input("Tell your name:- ")
        age = int(input("Tell your age:- "))
        email = input("Tell your mail:- ")
        roll_no = input("Tell your roll no:- ")

        if not Persons.validate_email(email):
            print("Invalid email")
            return

        for i in data["Students"]:
            if i["roll_no"] == roll_no:
                print("Student already exists")
                return        
            
        data["Students"].append({
            "name": name,
            "age": age,
            "email": email,
            "roll_no": roll_no,
            "grades": {}
        })
        save()
        print(f"Student {name} registered successfully") 

    def show_details(self):
        roll_no = input("Enter roll no:- ")
        for i in data["Students"]:
            if i["roll_no"] == roll_no:
                grades = i["grades"]
                avg = sum(grades.values())/len(grades) if grades else 0

                print(f"\n Name : {i["name"]}")
                print(f"Roll no : {i["roll_no"]}")
                print(f"Grades : {grades}")
                print(f"Average : {avg:.1f}")
                return
        print("Student not found")    

    def add_grade(self):
        roll_no = input("Tell the roll no:- ")
        subject = input("Subject:- ")
        marks = float(input("Marks:- "))

        for i in data["Students"]:
            if i["roll_no"] == roll_no:
                i["grades"][subject] = marks
                save()
                print("grade added successfully")
                return
        print("Student not found")    


class Teachers(Persons):
    def get_roles(self):
        return "Teacher"
    
    def register(self):
        name = input("Tell your name:- ")
        age = int(input("Tell your age:- "))
        email = input("Tell your mail:- ")
        emp_id = input("Tell your emp_id number:- ")
        subject = input("Subject:- ")

        if not Persons.validate_email(email):
            print("Invalid email")
            return
        
        for i in data["Teachers"]:
            if i["emp_id"] == emp_id:
                print("Teacher already exists")
                return
            
        data["Teachers"].append({
            "name": name,
            "age": age,
            "email": email,
            "emp_id": emp_id,
            "subject": subject
        })
        save()
        print(f"Teacher {name} registered successfully")   

    def show_details(self):
        emp_id = input("Enter emp_id no:- ")
        for i in data["Teachers"]:
            if i["emp_id"] == emp_id:

                print(f"\n Name : {i["name"]}")
                print(f"Subject : {i["subject"]}")
                print(f"Emp ID : {i["emp_id"]}")
                return
        print("Teacher not found") 

stud = Students()
tech = Teachers()         
        
print("Press 1 to register a student")
print("Press 2 to register a student")
print("Press 3 to add grades")
print("Press 4 to show student details")
print("Press 5 to show teacher details")

choice = int(input("Enter your choice:- "))

if choice == 1:
    stud.register()

elif choice == 2:
    tech.register()

elif choice == 3:
    stud.add_grade()

elif choice == 4:
    stud.show_details()

elif choice == 5:
    tech.show_details()

else:
    print("\nEnter valid choice!\n")    
