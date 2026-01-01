# main.py

from admin import Ambulance
from staff import Staff, Doctor, Nurse
from exceptions import (
    InvalidVehicleNumberException,
    DuplicateEmpIDException,
    DuplicateAmbulanceIDException,
    OwnershipExcepiton,
    InvalidEmpIDException,
)
from db import get_connection
import csv
import webbrowser


# EXPORT CSV (Now reads from MySQL instead of Ambulance.ambulances list)
def export_to_csv(filename="ambulance_data.csv"):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT * FROM ambulances")
    ambulances = cursor.fetchall()

    if not ambulances:
        print(" No ambulance data to export.")
        return

    try:
        with open(filename, mode="w", newline="") as file:
            writer = csv.writer(file)
            writer.writerow(
                [
                    "ID",
                    "Vehicle No",
                    "Ownership",
                    "Driver Name",
                    "Phone No",
                    "Facilities",
                ]
            )

            for amb in ambulances:
                writer.writerow(
                    [
                        amb["id"],
                        amb["vehicle_no"],
                        amb["ownership"],
                        amb["driver_name"],
                        amb["phone_no"],
                        amb["facilities"],
                    ]
                )

        print(f" Ambulance data exported to '{filename}'.")

        try:
            webbrowser.open(filename)
        except Exception:
            pass

    except Exception as e:
        print(f"Failed to export data: {e}")

    conn.close()


# FACILITIES INPUT
def get_facilities_input():
    options = ["oxygen", "ventilator", "duty doctor", "nurse"]
    print("\n========== AVAILABLE FACILITIES ==========")
    for idx, option in enumerate(options, 1):
        print(f"{idx}. {option}")

    selected = input("Enter choices (e.g., 1,3): ").split(",")
    facilities = []

    for item in selected:
        item = item.strip()
        if item.isdigit():
            index = int(item)
            if 1 <= index <= len(options):
                facilities.append(options[index - 1])

    return facilities


# MENU
def main_menu():
    print("\n================ WELCOME TO AMBULANCE MANAGEMENT SYSTEM ================")
    print("1] ADD AMBULANCE\t\t2] VIEW SUMMARY\t\t3] EDIT AMBULANCE")
    print("4] DELETE AMBULANCE\t\t5] ADD STAFF\t\t6] ASSIGN STAFF TO AMBULANCE")
    print("7] EXPORT AMBULANCE DATA TO EXCEL (.CSV)")
    print("=============================== *** ENTER 0 TO EXIT *** ===============================")


# MAIN LOOP
choice = 100

while choice != 0:
    main_menu()
    try:
        choice = int(input("\nEnter your choice: "))

        while choice not in (0, 9):

            # 1. ADD AMBULANCE
            if choice == 1:
                try:
                    amb_id = input("Enter Ambulance ID: ")

                    if not amb_id.isdigit():
                        raise InvalidEmpIDException()
                    amb_id = int(amb_id)

                    # Check duplicate in MySQL
                    conn = get_connection()
                    cursor = conn.cursor()
                    cursor.execute("SELECT id FROM ambulances WHERE id=%s", (amb_id,))
                    if cursor.fetchone():
                        raise DuplicateAmbulanceIDException()
                    conn.close()

                    vehicle_no = input("Enter Vehicle Number: ")
                    if len(vehicle_no) > 10 or not vehicle_no.lower().startswith("ka"):
                        raise InvalidVehicleNumberException()

                    ownership = input("Enter Ownership (own/outsourced): ")
                    if ownership.lower() not in ["own", "outsourced"]:
                        raise OwnershipExcepiton()

                    driver_name = input("Enter Driver Name: ")
                    phone_no = input("Enter Phone Number: ")
                    facilities = get_facilities_input()

                    amb = Ambulance(amb_id, vehicle_no, ownership, driver_name, phone_no, facilities)
                    amb.set_details()

                except Exception as e:
                    print(f"Error: {e}")

                print("\n1] ADD NEW AMBULANCE")
                print("2] VIEW SUMMARY")
                print("9] GO BACK TO MAIN MENU")
                choice = int(input("Enter choice: "))

            # 2. VIEW SUMMARY
            elif choice == 2:
                amb = Ambulance(0, "ka00", "own", "", "", [])
                amb.print_summary()

                print("\n9] GO BACK TO MAIN MENU")
                print("0] EXIT")
                choice = int(input("Enter choice: "))

            # 3. EDIT AMBULANCE
            elif choice == 3:
                amb_id = int(input("Enter Ambulance ID to edit: "))
                key = input("Enter field (vehicle_no/ownership/driver_name/phone_no): ")
                value = input("Enter new value: ")

                amb = Ambulance(0, "ka00", "own", "", "", [])
                amb.edit_details(amb_id, key, value)

                print("\n9] GO BACK TO MAIN MENU")
                choice = int(input("Enter choice: "))

            # 4. DELETE AMBULANCE
            elif choice == 4:
                amb_id = int(input("Enter Ambulance ID to delete: "))

                amb = Ambulance(0, "ka00", "own", "", "", [])
                amb.delete_ambulance(amb_id)

                print("\n9] GO BACK TO MAIN MENU")
                choice = int(input("Enter choice: "))

            # 5. ADD STAFF
            elif choice == 5:
                try:
                    emp_id = input("Enter Staff Employee ID: ")

                    if not emp_id.isdigit():
                        raise InvalidEmpIDException()
                    emp_id = int(emp_id)

                    conn = get_connection()
                    cursor = conn.cursor()
                    cursor.execute("SELECT emp_id FROM staff WHERE emp_id=%s", (emp_id,))
                    if cursor.fetchone():
                        raise DuplicateEmpIDException()
                    conn.close()

                    name = input("Enter Staff Name: ")
                    phone = input("Enter Phone Number: ")
                    department = input("Enter Department: ")
                    role = input("Enter Role (doctor/nurse): ").lower()

                    if role == "doctor":
                        speciality = input("Enter Doctor's Speciality: ")
                        staff = Doctor(emp_id, name, phone, department, speciality)
                    elif role == "nurse":
                        staff = Nurse(emp_id, name, phone, department)
                    else:
                        print("Invalid role.")
                        continue

                    staff.set_details()

                except Exception as e:
                    print(f"Error: {e}")

                print("\n5] ADD STAFF")
                print("9] GO BACK TO MAIN MENU")
                choice = int(input("Enter choice: "))

            # 6. ASSIGN STAFF
            elif choice == 6:
                print("\n=========== AVAILABLE STAFF ===========")
                available = Staff.get_all_available_staff()

                if not available:
                    print("No available staff.")
                else:
                    for s in available:
                        print(f"ID: {s['emp_id']} | Name: {s['name']} | Role: {s['role']}")

                    amb_id = int(input("Enter Ambulance ID: "))
                    staff_id = int(input("Enter Staff ID: "))

                    amb = Ambulance(0, "ka00", "own", "", "", [])
                    amb.assign_staff(amb_id, staff_id)

                print("\n9] GO BACK TO MAIN MENU")
                choice = int(input("Enter choice: "))

            # 7. EXPORT CSV
            elif choice == 7:
                export_to_csv()
                print("\n9] GO BACK TO MAIN MENU")
                choice = int(input("Enter choice: "))

            else:
                print("Invalid choice.")
                print("9] GO BACK TO MAIN MENU")
                choice = int(input("Enter choice: "))

    except ValueError:
        print("Please enter a valid number.")
