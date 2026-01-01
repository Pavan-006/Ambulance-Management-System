# gui.py

import tkinter as tk
from tkinter import messagebox, ttk
from admin import Ambulance
from staff import Doctor, Nurse
from db import get_connection
from exceptions import *

# MAIN WINDOW
root = tk.Tk()
root.title("Ambulance Management System")
root.geometry("600x450")

# ADD AMBULANCE
def add_ambulance_window():
    win = tk.Toplevel(root)
    win.title("Add Ambulance")
    win.geometry("400x400")

    fields = [
        ("Ambulance ID", "id"),
        ("Vehicle Number", "vehicle"),
        ("Ownership (own/outsourced)", "ownership"),
        ("Driver Name", "driver"),
        ("Phone No", "phone"),
        ("Facilities (comma separated)", "facilities"),
    ]

    entries = {}

    for label, key in fields:
        tk.Label(win, text=label).pack()
        ent = tk.Entry(win)
        ent.pack()
        entries[key] = ent

    def save():
        try:
            amb = Ambulance(
                int(entries["id"].get()),
                entries["vehicle"].get(),
                entries["ownership"].get(),
                entries["driver"].get(),
                entries["phone"].get(),
                entries["facilities"].get().split(",")
            )
            amb.set_details()
            messagebox.showinfo("Success", "Ambulance Added Successfully")
            win.destroy()
        except Exception as e:
            messagebox.showerror("Error", str(e))

    tk.Button(win, text="Add Ambulance", command=save).pack(pady=10)

# VIEW AMBULANCE SUMMARY (MYSQL)
def view_summary():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT * FROM ambulances")
    rows = cursor.fetchall()
    conn.close()

    if not rows:
        messagebox.showinfo("Summary", "No ambulances found")
        return

    win = tk.Toplevel(root)
    win.title("Ambulance Summary")
    win.geometry("700x300")

    cols = ("ID", "Vehicle", "Ownership", "Driver", "Phone", "Facilities")
    tree = ttk.Treeview(win, columns=cols, show="headings")

    for col in cols:
        tree.heading(col, text=col)
        tree.column(col, width=100)

    for r in rows:
        tree.insert("", tk.END, values=(
            r["id"],
            r["vehicle_no"],
            r["ownership"],
            r["driver_name"],
            r["phone_no"],
            r["facilities"]
        ))

    tree.pack(expand=True, fill="both")

# ADD STAFF
def add_staff_window():
    win = tk.Toplevel(root)
    win.title("Add Staff")
    win.geometry("400x350")

    labels = [
        ("Employee ID", "id"),
        ("Name", "name"),
        ("Phone", "phone"),
        ("Department", "dept"),
        ("Role (doctor/nurse)", "role"),
        ("Speciality (Doctor only)", "spec"),
    ]

    entries = {}
    for text, key in labels:
        tk.Label(win, text=text).pack()
        ent = tk.Entry(win)
        ent.pack()
        entries[key] = ent

    def save():
        try:
            role = entries["role"].get().lower()
            if role == "doctor":
                staff = Doctor(
                    int(entries["id"].get()),
                    entries["name"].get(),
                    entries["phone"].get(),
                    entries["dept"].get(),
                    entries["spec"].get()
                )
            elif role == "nurse":
                staff = Nurse(
                    int(entries["id"].get()),
                    entries["name"].get(),
                    entries["phone"].get(),
                    entries["dept"].get()
                )
            else:
                raise Exception("Role must be doctor or nurse")

            staff.set_details()
            messagebox.showinfo("Success", "Staff Added Successfully")
            win.destroy()
        except Exception as e:
            messagebox.showerror("Error", str(e))

    tk.Button(win, text="Add Staff", command=save).pack(pady=10)

# ASSIGN STAFF (MYSQL DIRECT)
def assign_staff_window():
    win = tk.Toplevel(root)
    win.title("Assign Staff")
    win.geometry("300x200")

    tk.Label(win, text="Ambulance ID").pack()
    amb_entry = tk.Entry(win)
    amb_entry.pack()

    tk.Label(win, text="Staff ID").pack()
    staff_entry = tk.Entry(win)
    staff_entry.pack()

    def assign():
        try:
            amb_id = int(amb_entry.get())
            staff_id = int(staff_entry.get())

            conn = get_connection()
            cursor = conn.cursor()

            # check staff availability
            cursor.execute("SELECT assigned FROM staff WHERE emp_id=%s", (staff_id,))
            row = cursor.fetchone()

            if not row:
                raise Exception("Staff not found")

            if row[0] == 1:
                raise Exception("Staff already assigned")

            cursor.execute(
                "INSERT INTO ambulance_staff (amb_id, staff_id) VALUES (%s, %s)",
                (amb_id, staff_id)
            )
            cursor.execute(
                "UPDATE staff SET assigned=1 WHERE emp_id=%s",
                (staff_id,)
            )

            conn.commit()
            conn.close()

            messagebox.showinfo("Success", "Staff Assigned Successfully")
            win.destroy()

        except Exception as e:
            messagebox.showerror("Error", str(e))

    tk.Button(win, text="Assign Staff", command=assign).pack(pady=10)


# MAIN MENU
tk.Label(root, text="Ambulance Management System", font=("Arial", 16)).pack(pady=15)

tk.Button(root, text="Add Ambulance", width=30, command=add_ambulance_window).pack(pady=5)
tk.Button(root, text="View Ambulance Summary", width=30, command=view_summary).pack(pady=5)
tk.Button(root, text="Add Staff", width=30, command=add_staff_window).pack(pady=5)
tk.Button(root, text="Assign Staff", width=30, command=assign_staff_window).pack(pady=5)
tk.Button(root, text="Exit", width=30, command=root.quit).pack(pady=15)

root.mainloop()
