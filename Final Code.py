import tkinter as tk
from tkinter import ttk, messagebox
from functools import reduce
from datetime import datetime
import json
import os

patients = []
departments = set()
doctors = {}  # doctor_id -> {"name":..., "spec":...}
patient_records = {}  # pid -> dict
next_pid = 1
next_doc_id = 1
DATA_JSON = "hospital_records.json"
DATA_TXT = "hospital_records.txt"

def save_all_to_files():
    try:
        with open(DATA_JSON, "w") as jf:
            json.dump({
                "patients": patients,
                "departments": list(departments),
                "doctors": doctors,
                "patient_records": patient_records,
                "next_pid": next_pid,
                "next_doc_id": next_doc_id
            }, jf, indent=2)
        with open(DATA_TXT, "w") as tf:
            for pid, d in patient_records.items():
                tf.write(f"{pid} | {d['name']} | {d['age']} | {d['dept']} | {d['disease']} | {d['doctor'] if d.get('doctor') else 'None'} | {d['registered']}\n")
    except Exception as e:
        messagebox.showerror("Save Error", f"Error saving files: {e}")

def load_all_from_files():
    global patients, departments, doctors, patient_records, next_pid, next_doc_id
    if os.path.exists(DATA_JSON):
        try:
            with open(DATA_JSON, "r") as jf:
                data = json.load(jf)
                patients = data.get("patients", [])
                departments = set(data.get("departments", []))
                doctors = data.get("doctors", {})
                patient_records = data.get("patient_records", {})
                next_pid = data.get("next_pid", 1)
                next_doc_id = data.get("next_doc_id", 1)
        except Exception as e:
            messagebox.showerror("Load Error", f"Error loading data: {e}")

def make_tuple_example(pid, name, age, dept, disease):
    return (pid, name, age, dept, disease)

def add_patient(name, age, dept="General", disease="Not specified"):
    global next_pid
    try:
        age = int(age)
    except:
        raise ValueError("Age must be an integer")
    pid = next_pid
    next_pid += 1
    patients.append(name)
    departments.add(dept)
    registered = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    patient_records[str(pid)] = {
        "name": name,
        "age": age,
        "dept": dept,
        "disease": disease,
        "registered": registered,
        "doctor": None
    }
    save_all_to_files()
    return pid, make_tuple_example(pid, name, age, dept, disease)

def add_doctor(name, spec="General"):
    global next_doc_id
    did = str(next_doc_id)
    next_doc_id += 1
    doctors[did] = {"name": name, "spec": spec}
    save_all_to_files()
    return did

def assign_doctor(pid, doc_id):
    if str(pid) not in patient_records:
        raise KeyError("Patient ID not found")
    if str(doc_id) not in doctors:
        raise KeyError("Doctor ID not found")
    patient_records[str(pid)]["doctor"] = doctors[str(doc_id)]["name"]
    save_all_to_files()

def calculate_bill(pid, *charges):
    if str(pid) not in patient_records:
        raise KeyError("Patient not found")
    try:
        charges = [float(x) for x in charges]
    except:
        raise ValueError("Charges must be numeric")
    total = sum(charges)
    if total > 10000:
        discount = 0.15
    elif total > 5000:
        discount = 0.10
    elif total > 2000:
        discount = 0.05
    else:
        discount = 0.0
    # apply GST and discount
    gst = total * 0.18
    subtotal = total + gst
    final = subtotal * (1 - discount)
    return {"total": total, "gst": gst, "discount": discount, "final": final}

def factorial(n):
    if n <= 1:
        return 1
    return n * factorial(n - 1)

def billing_analysis():
    bills = [1200, 3500, 6000, 800, 4000, 15000]
    gst_added = list(map(lambda x: x + x*0.18, bills))
    high_bills = list(filter(lambda x: x > 3000, gst_added))
    total_revenue = reduce(lambda a, b: a + b, gst_added)
    return gst_added, high_bills, total_revenue

def search_patients(keyword):
    keyword = str(keyword).strip().lower()
    results = []
    for pid, data in patient_records.items():
        if keyword in pid or keyword in data["name"].lower() or keyword in data["dept"].lower() or (data.get("doctor") and keyword in data["doctor"].lower()):
            results.append((pid, data))
    return results

# GUI
app = tk.Tk()
app.title("Hospital Management System")
app.geometry("900x600")
app.resizable(False, False)

tab_control = ttk.Notebook(app)
tab_reg = ttk.Frame(tab_control)
tab_view = ttk.Frame(tab_control)
tab_billing = ttk.Frame(tab_control)
tab_doctor = ttk.Frame(tab_control)
tab_stats = ttk.Frame(tab_control)
tab_misc = ttk.Frame(tab_control)
tab_control.add(tab_reg, text="Register")
tab_control.add(tab_view, text="View / Search")
tab_control.add(tab_billing, text="Billing")
tab_control.add(tab_doctor, text="Doctors")
tab_control.add(tab_stats, text="Summary")
tab_control.add(tab_misc, text="Misc")
tab_control.pack(expand=1, fill="both")

# Register tab widgets
ttk.Label(tab_reg, text="Name").grid(column=0, row=0, padx=8, pady=8, sticky="w")
entry_name = ttk.Entry(tab_reg, width=30)
entry_name.grid(column=1, row=0, padx=8, pady=8)
ttk.Label(tab_reg, text="Age").grid(column=0, row=1, padx=8, pady=8, sticky="w")
entry_age = ttk.Entry(tab_reg, width=10)
entry_age.grid(column=1, row=1, padx=8, pady=8, sticky="w")
ttk.Label(tab_reg, text="Department").grid(column=0, row=2, padx=8, pady=8, sticky="w")
entry_dept = ttk.Entry(tab_reg, width=20)
entry_dept.grid(column=1, row=2, padx=8, pady=8, sticky="w")
ttk.Label(tab_reg, text="Disease").grid(column=0, row=3, padx=8, pady=8, sticky="w")
entry_dis = ttk.Entry(tab_reg, width=30)
entry_dis.grid(column=1, row=3, padx=8, pady=8, sticky="w")

def on_register():
    name = entry_name.get().strip()
    age = entry_age.get().strip()
    dept = entry_dept.get().strip() or "General"
    disease = entry_dis.get().strip() or "Not specified"
    if not name or not age:
        messagebox.showwarning("Input Error", "Name and age required")
        return
    try:
        pid, tup = add_patient(name, age, dept, disease)
        messagebox.showinfo("Registered", f"Patient ID: {pid}\nTuple: {tup}")
        entry_name.delete(0, tk.END)
        entry_age.delete(0, tk.END)
        entry_dept.delete(0, tk.END)
        entry_dis.delete(0, tk.END)
    except Exception as e:
        messagebox.showerror("Error", str(e))

btn_register = ttk.Button(tab_reg, text="Register Patient", command=on_register)
btn_register.grid(column=1, row=4, padx=8, pady=12, sticky="w")

# View / Search tab
search_var = tk.StringVar()
ttk.Label(tab_view, text="Search by ID / Name / Dept / Doctor").grid(column=0, row=0, padx=8, pady=8, sticky="w")
entry_search = ttk.Entry(tab_view, width=40, textvariable=search_var)
entry_search.grid(column=1, row=0, padx=8, pady=8)
listbox_results = tk.Listbox(tab_view, width=110, height=20)
listbox_results.grid(column=0, row=2, columnspan=3, padx=8, pady=8)

def on_search():
    listbox_results.delete(0, tk.END)
    q = search_var.get().strip()
    if not q:
        # show all
        for pid, data in patient_records.items():
            listbox_results.insert(tk.END, f"{pid} | {data['name']} | {data['age']} | {data['dept']} | {data['disease']} | {data.get('doctor')}")
        return
    results = search_patients(q)
    if not results:
        listbox_results.insert(tk.END, "No matching records")
        return
    for pid, data in results:
        listbox_results.insert(tk.END, f"{pid} | {data['name']} | {data['age']} | {data['dept']} | {data['disease']} | {data.get('doctor')}")

btn_search = ttk.Button(tab_view, text="Search / Show All", command=on_search)
btn_search.grid(column=2, row=0, padx=8, pady=8)

# Billing tab
ttk.Label(tab_billing, text="Patient ID").grid(column=0, row=0, padx=8, pady=8, sticky="w")
entry_bill_pid = ttk.Entry(tab_billing, width=10)
entry_bill_pid.grid(column=1, row=0, padx=8, pady=8, sticky="w")
ttk.Label(tab_billing, text="Charges (comma separated)").grid(column=0, row=1, padx=8, pady=8, sticky="w")
entry_charges = ttk.Entry(tab_billing, width=40)
entry_charges.grid(column=1, row=1, padx=8, pady=8, sticky="w")
text_bill_output = tk.Text(tab_billing, width=80, height=15)
text_bill_output.grid(column=0, row=3, columnspan=3, padx=8, pady=8)

def on_calculate_bill():
    text_bill_output.delete("1.0", tk.END)
    pid = entry_bill_pid.get().strip()
    charges_raw = entry_charges.get().strip()
    if not pid or not charges_raw:
        messagebox.showwarning("Input error", "Provide Patient ID and charges")
        return
    try:
        charges = [c.strip() for c in charges_raw.split(",") if c.strip()]
        res = calculate_bill(pid, *charges)
        out = (
            f"Patient ID: {pid}\n"
            f"Total (without GST): {res['total']:.2f}\n"
            f"GST (18%): {res['gst']:.2f}\n"
            f"Discount applied: {res['discount']*100:.1f}%\n"
            f"Final Amount: {res['final']:.2f}\n"
        )
        text_bill_output.insert(tk.END, out)
    except Exception as e:
        messagebox.showerror("Billing Error", str(e))

btn_calc = ttk.Button(tab_billing, text="Calculate Bill", command=on_calculate_bill)
btn_calc.grid(column=2, row=1, padx=8, pady=8)

# Doctors tab
ttk.Label(tab_doctor, text="Doctor Name").grid(column=0, row=0, padx=8, pady=8, sticky="w")
entry_doc_name = ttk.Entry(tab_doctor, width=30)
entry_doc_name.grid(column=1, row=0, padx=8, pady=8)
ttk.Label(tab_doctor, text="Specialization").grid(column=0, row=1, padx=8, pady=8, sticky="w")
entry_doc_spec = ttk.Entry(tab_doctor, width=30)
entry_doc_spec.grid(column=1, row=1, padx=8, pady=8)
listbox_docs = tk.Listbox(tab_doctor, width=80, height=10)
listbox_docs.grid(column=0, row=4, columnspan=3, padx=8, pady=8)

def refresh_doctors():
    listbox_docs.delete(0, tk.END)
    for did, d in doctors.items():
        listbox_docs.insert(tk.END, f"{did} | {d['name']} | {d['spec']}")

def on_add_doctor():
    name = entry_doc_name.get().strip()
    spec = entry_doc_spec.get().strip() or "General"
    if not name:
        messagebox.showwarning("Input", "Doctor name required")
        return
    did = add_doctor(name, spec)
    messagebox.showinfo("Doctor Added", f"Doctor ID: {did}")
    entry_doc_name.delete(0, tk.END)
    entry_doc_spec.delete(0, tk.END)
    refresh_doctors()

ttk.Label(tab_doctor, text="Assign Doctor - Patient ID").grid(column=0, row=2, padx=8, pady=8, sticky="w")
entry_assign_pid = ttk.Entry(tab_doctor, width=10)
entry_assign_pid.grid(column=1, row=2, padx=8, pady=8, sticky="w")
ttk.Label(tab_doctor, text="Doctor ID").grid(column=0, row=3, padx=8, pady=8, sticky="w")
entry_assign_did = ttk.Entry(tab_doctor, width=10)
entry_assign_did.grid(column=1, row=3, padx=8, pady=8, sticky="w")

def on_assign_doctor():
    pid = entry_assign_pid.get().strip()
    did = entry_assign_did.get().strip()
    try:
        assign_doctor(pid, did)
        messagebox.showinfo("Assigned", f"Doctor {did} assigned to patient {pid}")
        entry_assign_pid.delete(0, tk.END)
        entry_assign_did.delete(0, tk.END)
        refresh_doctors()
    except Exception as e:
        messagebox.showerror("Assign Error", str(e))

btn_add_doc = ttk.Button(tab_doctor, text="Add Doctor", command=on_add_doctor)
btn_add_doc.grid(column=2, row=0, padx=8, pady=8)
btn_assign = ttk.Button(tab_doctor, text="Assign Doctor", command=on_assign_doctor)
btn_assign.grid(column=2, row=3, padx=8, pady=8)

# Summary tab
text_summary = tk.Text(tab_stats, width=100, height=28)
text_summary.grid(column=0, row=0, padx=8, pady=8)

def on_show_summary():
    text_summary.delete("1.0", tk.END)
    patient_names = [d["name"].upper() for d in patient_records.values()]
    dept_count = {}
    for d in patient_records.values():
        dept_count[d["dept"]] = dept_count.get(d["dept"], 0) + 1
    # comprehension examples
    ages = {d["age"] for d in patient_records.values()}
    doc_assignments = {pid: d.get("doctor") for pid, d in patient_records.items() if d.get("doctor")}
    gst_added, high_bills, total_revenue = billing_analysis()
    out = []
    out.append(f"Total Patients: {len(patient_records)}")
    out.append(f"Patient Names (uppercase): {patient_names}")
    out.append(f"Departments count: {dept_count}")
    out.append(f"Unique ages (set comprehension): {ages}")
    out.append(f"Doctor assignments (dict comp filtered): {doc_assignments}")
    out.append(f"Billing Analysis GST added list: {gst_added}")
    out.append(f"High bills (>3000): {high_bills}")
    out.append(f"Total revenue estimate: {total_revenue:.2f}")
    out.append(f"Doctors list: {doctors}")
    text_summary.insert(tk.END, "\n\n".join(out))

btn_summary = ttk.Button(tab_stats, text="Show Summary", command=on_show_summary)
btn_summary.grid(column=0, row=1, sticky="w", padx=8, pady=8)

# Misc tab: save/load, factorial demo, export report
ttk.Label(tab_misc, text="Load data from files on startup and save periodically").grid(column=0, row=0, padx=8, pady=8, sticky="w")
btn_load = ttk.Button(tab_misc, text="Load Data Now", command=lambda: (load_all_from_files(), messagebox.showinfo("Loaded", "Data loaded.")))
btn_load.grid(column=0, row=1, padx=8, pady=8, sticky="w")
btn_save = ttk.Button(tab_misc, text="Save Data Now", command=lambda: (save_all_to_files(), messagebox.showinfo("Saved", "Data saved.")))
btn_save.grid(column=1, row=1, padx=8, pady=8, sticky="w")

ttk.Label(tab_misc, text="Recursive Demo (factorial)").grid(column=0, row=2, padx=8, pady=8, sticky="w")
entry_fact = ttk.Entry(tab_misc, width=10)
entry_fact.grid(column=1, row=2, padx=8, pady=8, sticky="w")
def on_factorial():
    try:
        n = int(entry_fact.get().strip())
        if n < 0:
            messagebox.showerror("Error", "Enter non-negative integer")
            return
        res = factorial(n)
        messagebox.showinfo("Factorial", f"Factorial of {n} is {res}")
    except Exception as e:
        messagebox.showerror("Error", str(e))
btn_fact = ttk.Button(tab_misc, text="Compute", command=on_factorial)
btn_fact.grid(column=2, row=2, padx=8, pady=8)

def on_export_txt():
    try:
        save_all_to_files()
        messagebox.showinfo("Exported", f"Exported to {DATA_TXT} and {DATA_JSON}")
    except Exception as e:
        messagebox.showerror("Export Error", str(e))

btn_export = ttk.Button(tab_misc, text="Export Reports (txt/json)", command=on_export_txt)
btn_export.grid(column=0, row=3, padx=8, pady=8)

# Load data at start
load_all_from_files()
refresh_doctors()
on_search()

# run app
app.mainloop()
