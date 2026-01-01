# admin.py

from exceptions import InvalidVehicleNumberException, DuplicateAmbulanceIDException, OwnershipExcepiton
from utils import Utility
from db import get_connection


class Ambulance(Utility):

    def __init__(self, id, vehicle_no, ownership, driver_name, phone_no, facilities):

        # Validate vehicle number
        if len(vehicle_no) > 10 or not vehicle_no.lower().startswith("ka"):
            raise InvalidVehicleNumberException()

        # Check for duplicate ID in MySQL
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT id FROM ambulances WHERE id = %s", (id,))
        if cursor.fetchone():
            conn.close()
            raise DuplicateAmbulanceIDException(f"Ambulance ID {id} already exists.")
        conn.close()

        # Assign object properties
        self.id = id
        self.vehicle_no = vehicle_no
        self.ownership = ownership
        self.driver_name = driver_name
        self.phone_no = phone_no
        self.facilities = facilities


    # INSERT NEW AMBULANCE INTO MYSQL
    def set_details(self):
        conn = get_connection()
        cursor = conn.cursor()

        sql = """
            INSERT INTO ambulances 
            (id, vehicle_no, ownership, driver_name, phone_no, facilities)
            VALUES (%s, %s, %s, %s, %s, %s)
        """

        cursor.execute(sql, (
            self.id,
            self.vehicle_no,
            self.ownership,
            self.driver_name,
            self.phone_no,
            ",".join(self.facilities)
        ))

        conn.commit()
        conn.close()

        print(f" Ambulance ID {self.id} added to MySQL!")


    # get_details (unused now)
    def get_details(self):
        print("\n get_details() is not used now because data is stored in MySQL.")


    # UPDATE AMBULANCE FIELD
    def edit_details(self, id, key, value):
        conn = get_connection()
        cursor = conn.cursor()

        sql = f"UPDATE ambulances SET {key} = %s WHERE id = %s"
        cursor.execute(sql, (value, id))

        conn.commit()
        conn.close()

        print(" Ambulance details updated in MySQL.")


    # DELETE AMBULANCE
    def delete_ambulance(self, id):
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("DELETE FROM ambulances WHERE id = %s", (id,))
        conn.commit()
        conn.close()

        print(f" Ambulance ID {id} deleted from MySQL.")


    # ASSIGN STAFF TO AMBULANCE
    def assign_staff(self, amb_id, emp_id):
        conn = get_connection()
        cursor = conn.cursor()

        # Check if staff exists and is available
        cursor.execute("SELECT assigned FROM staff WHERE emp_id = %s", (emp_id,))
        row = cursor.fetchone()

        if not row:
            print("Staff not found.")
            conn.close()
            return

        if row[0] == 1:
            print("Staff already assigned to another ambulance.")
            conn.close()
            return

        # Insert into assignment table
        cursor.execute(
            "INSERT INTO ambulance_staff (amb_id, staff_id) VALUES (%s, %s)",
            (amb_id, emp_id)
        )

        # Mark staff as assigned
        cursor.execute(
            "UPDATE staff SET assigned = 1 WHERE emp_id = %s",
            (emp_id,)
        )

        conn.commit()
        conn.close()

        print(f"Staff ID {emp_id} assigned to Ambulance ID {amb_id}.")


    # PRINT SUMMARY - FETCH ALL FROM MYSQL
    def print_summary(self):
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)

        cursor.execute("SELECT * FROM ambulances")
        rows = cursor.fetchall()

        print("\n=========  AMBULANCE SUMMARY =========")
        print(f"Total Ambulances: {len(rows)}")

        own = sum(1 for r in rows if r['ownership'].lower() == "own")
        outsourced = len(rows) - own

        print(f"Own: {own}, Outsourced: {outsourced}")
        print("==========  DETAILS ========== ")

        for r in rows:
            print(f"\nAmbulance ID: {r['id']}")
            print(f"Vehicle No: {r['vehicle_no']}")
            print(f"Ownership: {r['ownership']}")
            print(f"Driver Name: {r['driver_name']}")
            print(f"Phone No: {r['phone_no']}")
            print(f"Facilities: {r['facilities']}")
            print("-" * 40)

        conn.close()
