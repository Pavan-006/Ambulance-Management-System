# staff.py

from exceptions import DuplicateEmpIDException
from utils import Utility
from db import get_connection


class Staff(Utility):

    def __init__(self, emp_id, name, phone, department):
        self.emp_id = emp_id
        self.name = name
        self.phone = phone
        self.department = department
        self.role = "General"     
        self.assigned = False     


    # INSERT STAFF INTO MYSQL
    def set_details(self):
        conn = get_connection()
        cursor = conn.cursor()

        sql = """
            INSERT INTO staff (emp_id, name, phone, department, role, assigned)
            VALUES (%s, %s, %s, %s, %s, %s)
        """

        cursor.execute(sql, (
            self.emp_id,
            self.name,
            self.phone,
            self.department,
            self.role,
            0         # 0 = Not Assigned
        ))

        conn.commit()
        conn.close()

        print(f"Staff ID {self.emp_id} stored in MySQL successfully.")


    # PRINT STAFF DETAILS
    def get_details(self):
        print(f"ID: {self.emp_id}")
        print(f"Name: {self.name}")
        print(f"Phone: {self.phone}")
        print(f"Department: {self.department}")
        print(f"Role: {self.role}")
        print(f"Availability: {'Available' if not self.assigned else 'Assigned'}")


    # GET ALL AVAILABLE STAFF FROM MYSQL
    @classmethod
    def get_all_available_staff(cls):
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)

        cursor.execute("SELECT emp_id, name, role FROM staff WHERE assigned = 0")
        staff_list = cursor.fetchall()

        conn.close()
        return staff_list


# DOCTOR SUBCLASS
class Doctor(Staff):
    def __init__(self, emp_id, name, phone, department, speciality):
        super().__init__(emp_id, name, phone, department)
        self.speciality = speciality
        self.role = "Doctor"

    def get_details(self):
        super().get_details()
        print(f"Speciality: {self.speciality}")


# NURSE SUBCLASS
class Nurse(Staff):
    def __init__(self, emp_id, name, phone, department):
        super().__init__(emp_id, name, phone, department)
        self.role = "Nurse"
