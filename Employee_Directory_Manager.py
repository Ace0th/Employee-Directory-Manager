import json
import re
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
from pathlib import Path

DATA_FILE = Path(__file__).with_name("employees.json")

FIELDS = [
    ("Name", "name"),
    ("Phone", "phone"),
    ("Gmail", "gmail"),
    ("Date of Birth (DD/MM/YYYY)", "dob"),
    ("Date of Joining (DD/MM/YYYY)", "doj"),
    ("Role", "role"),
    ("Gender", "gender"),
    ("Salary (LPA)", "salary"),
]

ROLES = [
    "Web Developer", "Data Scientist", "Technical Writer",
    "Network Engineer", "IT Consultant", "Business Analyst",
    "Cloud Architect", "DevOps Engineer"
]
GENDERS = ["Male", "Female", "Other"]



SAMPLE_EMPLOYEES = [
    {"id": "1", "name": "Aarav Sharma", "phone": "9876501001", "gmail": "aarav.sharma@example.com", "dob": "12/04/2000", "doj": "15/01/2023", "role": "Web Developer", "gender": "Male", "salary": "6.50"},
    {"id": "2", "name": "Diya Patel", "phone": "9876501002", "gmail": "diya.patel@example.com", "dob": "23/08/1999", "doj": "01/06/2023", "role": "Data Scientist", "gender": "Female", "salary": "8.00"},
    {"id": "3", "name": "Ishaan Gupta", "phone": "9876501003", "gmail": "ishaan.gupta@example.com", "dob": "05/02/2001", "doj": "11/04/2023", "role": "Technical Writer", "gender": "Male", "salary": "5.20"},
    {"id": "4", "name": "Ananya Reddy", "phone": "9876501004", "gmail": "ananya.reddy@example.com", "dob": "17/11/1998", "doj": "19/09/2023", "role": "Network Engineer", "gender": "Female", "salary": "7.10"},
    {"id": "5", "name": "Kabir Mehta", "phone": "9876501005", "gmail": "kabir.mehta@example.com", "dob": "30/06/2000", "doj": "13/02/2023", "role": "IT Consultant", "gender": "Male", "salary": "9.00"},
    {"id": "6", "name": "Meera Nair", "phone": "9876501006", "gmail": "meera.nair@example.com", "dob": "09/01/1999", "doj": "12/05/2023", "role": "Business Analyst", "gender": "Female", "salary": "6.80"},
    {"id": "7", "name": "Arjun Singh", "phone": "9876501007", "gmail": "arjun.singh@example.com", "dob": "21/07/1997", "doj": "26/04/2023", "role": "Cloud Architect", "gender": "Male", "salary": "12.00"},
    {"id": "8", "name": "Sana Khan", "phone": "9876501008", "gmail": "sana.khan@example.com", "dob": "14/12/2001", "doj": "20/05/2023", "role": "DevOps Engineer", "gender": "Female", "salary": "10.50"},
    {"id": "9", "name": "Vivaan Joshi", "phone": "9876501009", "gmail": "vivaan.joshi@example.com", "dob": "03/03/2000", "doj": "08/07/2023", "role": "Web Developer", "gender": "Male", "salary": "5.80"},
    {"id": "10", "name": "Aisha Verma", "phone": "9876501010", "gmail": "aisha.verma@example.com", "dob": "28/05/1998", "doj": "17/08/2023", "role": "Data Scientist", "gender": "Female", "salary": "9.20"},
    {"id": "11", "name": "Reyansh Das", "phone": "9876501011", "gmail": "reyansh.das@example.com", "dob": "10/10/1999", "doj": "11/06/2023", "role": "Technical Writer", "gender": "Male", "salary": "4.80"},
    {"id": "12", "name": "Ira Kulkarni", "phone": "9876501012", "gmail": "ira.kulkarni@example.com", "dob": "16/04/2001", "doj": "02/02/2023", "role": "Network Engineer", "gender": "Female", "salary": "7.60"},
    {"id": "13", "name": "Aditya Rao", "phone": "9876501013", "gmail": "aditya.rao@example.com", "dob": "02/10/1997", "doj": "10/12/2021", "role": "IT Consultant", "gender": "Male", "salary": "8.40"},
    {"id": "14", "name": "Myra Kapoor", "phone": "9876501014", "gmail": "myra.kapoor@example.com", "dob": "19/06/1999", "doj": "03/04/2023", "role": "Business Analyst", "gender": "Female", "salary": "6.20"},
    {"id": "15", "name": "Rohan Iyer", "phone": "9876501015", "gmail": "rohan.iyer@example.com", "dob": "25/12/2000", "doj": "09/05/2022", "role": "Cloud Architect", "gender": "Male", "salary": "11.50"},
]

def load_employees():
    if not DATA_FILE.exists():
        return []
    try:
        with DATA_FILE.open("r", encoding="utf-8") as file:
            data = json.load(file)
        if not isinstance(data, list):
            raise ValueError("The JSON root must be a list.")
        return data
    except (json.JSONDecodeError, OSError, ValueError) as exc:
        messagebox.showerror(
            "Data file error",
            f"Could not read {DATA_FILE.name}.\n\n{exc}\n\n"
            "The application will start with an empty employee list. "
            "Your original file has not been overwritten."
        )
        return []


def save_employees(records):
    temp_file = DATA_FILE.with_suffix(".tmp")
    with temp_file.open("w", encoding="utf-8") as file:
        json.dump(records, file, indent=4, ensure_ascii=False)
    temp_file.replace(DATA_FILE)


class EmployeeManagementApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Employee Management System")
        self.root.geometry("1320x720")
        self.root.minsize(1050, 600)
        self.root.configure(bg="#eeeeee")

        self.employees = load_employees()
        # Load 15 demo employees on first run only. Existing JSON data is preserved.
        if not DATA_FILE.exists() and not self.employees:
            self.employees = [employee.copy() for employee in SAMPLE_EMPLOYEES]
            save_employees(self.employees)
        self.selected_id = None
        self.entries = {}
        self.search_field = tk.StringVar(value="Name")
        self.search_text = tk.StringVar()

        self.build_ui()
        self.refresh_table()

    def build_ui(self):
        style = ttk.Style()
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass

        style.configure("Treeview", rowheight=27, font=("Arial", 9))
        style.configure("Treeview.Heading", font=("Arial", 9, "bold"))
        style.configure("TButton", padding=7)
        style.configure("Title.TLabel", font=("Arial", 18, "bold"))
        style.configure("Section.TLabel", font=("Arial", 14, "bold"))

        main = tk.Frame(self.root, bg="#eeeeee", padx=12, pady=12)
        main.pack(fill="both", expand=True)

        # Left form panel
        form_panel = tk.Frame(main, bg="#e5e0dc", padx=15, pady=12,
                              relief="groove", bd=1, width=300)
        form_panel.pack(side="left", fill="y", padx=(0, 12))
        form_panel.pack_propagate(False)

        ttk.Label(form_panel, text="Employee Details",
                  style="Section.TLabel").pack(pady=(0, 12))

        self.id_var = tk.StringVar()
        self.add_field(form_panel, "ID", "id", readonly=True)

        for label, key in FIELDS:
            self.add_field(form_panel, label, key)

        button_frame = tk.Frame(form_panel, bg="#e5e0dc")
        button_frame.pack(fill="x", pady=(14, 0))

        self.new_button = ttk.Button(
            button_frame, text="New Employee", command=self.create_employee
        )
        self.new_button.pack(fill="x", pady=3)

        self.update_button = ttk.Button(
            button_frame, text="Update Employee", command=self.update_employee,
            state="disabled"
        )
        self.update_button.pack(fill="x", pady=3)

        self.delete_button = tk.Button(
            button_frame, text="Delete Employee", command=self.delete_employee,
            state="disabled", bg="#c0392b", fg="white",
            activebackground="#a93226", activeforeground="white",
            relief="flat", padx=8, pady=7, cursor="hand2"
        )
        self.delete_button.pack(fill="x", pady=3)

        ttk.Button(
            button_frame, text="Clear Fields", command=self.clear_form
        ).pack(fill="x", pady=3)

        # Right table panel
        table_panel = tk.Frame(main, bg="#eeeeee")
        table_panel.pack(side="left", fill="both", expand=True)

        ttk.Label(table_panel, text="Employee Management System",
                  style="Title.TLabel").pack(pady=(8, 18))

        search_bar = tk.Frame(table_panel, bg="#eeeeee")
        search_bar.pack(fill="x", pady=(0, 10))

        search_options = ["ID", "Name", "Phone", "Gmail", "Role", "Gender"]
        ttk.Combobox(
            search_bar, textvariable=self.search_field,
            values=search_options, state="readonly", width=13
        ).pack(side="left", padx=(0, 8))

        search_entry = ttk.Entry(search_bar, textvariable=self.search_text)
        search_entry.pack(side="left", fill="x", expand=True, padx=(0, 8))
        search_entry.bind("<Return>", lambda _event: self.search_employees())

        ttk.Button(search_bar, text="Search",
                   command=self.search_employees).pack(side="left", padx=3)
        ttk.Button(search_bar, text="View All",
                   command=self.view_all).pack(side="left", padx=3)

        columns = ("id", "name", "phone", "gmail", "dob", "doj",
                   "role", "gender", "salary")
        self.tree = ttk.Treeview(
            table_panel, columns=columns, show="headings", selectmode="browse"
        )

        headings = {
            "id": "ID", "name": "Name", "phone": "Phone",
            "gmail": "Gmail", "dob": "DOB", "doj": "DOJ",
            "role": "Role", "gender": "Gender", "salary": "Salary (LPA)"
        }
        widths = {
            "id": 45, "name": 115, "phone": 100, "gmail": 180,
            "dob": 90, "doj": 90, "role": 125, "gender": 65, "salary": 85
        }
        for col in columns:
            self.tree.heading(col, text=headings[col])
            self.tree.column(col, width=widths[col], minwidth=45,
                             anchor="center")

        y_scroll = ttk.Scrollbar(table_panel, orient="vertical",
                                 command=self.tree.yview)
        x_scroll = ttk.Scrollbar(table_panel, orient="horizontal",
                                 command=self.tree.xview)
        self.tree.configure(yscrollcommand=y_scroll.set,
                            xscrollcommand=x_scroll.set)

        self.tree.pack(side="top", fill="both", expand=True)
        y_scroll.pack(side="right", fill="y")
        x_scroll.pack(side="bottom", fill="x")
        self.tree.bind("<<TreeviewSelect>>", self.on_select)

        self.status_var = tk.StringVar(value="Ready")
        ttk.Label(table_panel, textvariable=self.status_var,
                  anchor="w").pack(fill="x", pady=(8, 0))

    def add_field(self, parent, label, key, readonly=False):
        tk.Label(parent, text=label, bg="#e5e0dc",
                 font=("Arial", 9, "bold"), anchor="w").pack(fill="x", pady=(4, 2))

        if key == "id":
            var = self.id_var
            widget = ttk.Entry(parent, textvariable=var, state="readonly")
        elif key == "role":
            var = tk.StringVar()
            widget = ttk.Combobox(parent, textvariable=var,
                                  values=ROLES, state="readonly")
        elif key == "gender":
            var = tk.StringVar()
            widget = ttk.Combobox(parent, textvariable=var,
                                  values=GENDERS, state="readonly")
        else:
            var = tk.StringVar()
            widget = ttk.Entry(parent, textvariable=var)

        widget.pack(fill="x", ipady=3, pady=(0, 2))
        self.entries[key] = var

    def next_id(self):
        existing = []
        for employee in self.employees:
            try:
                existing.append(int(employee.get("id", 0)))
            except (TypeError, ValueError):
                continue
        return str(max(existing, default=0) + 1)

    @staticmethod
    def valid_date(value, label):
        try:
            datetime.strptime(value.strip(), "%d/%m/%Y")
            return True
        except ValueError:
            messagebox.showerror(
                "Invalid date",
                f"{label} must be a real date in DD/MM/YYYY format.\n"
                "Example: 12/04/2000"
            )
            return False

    def get_form_data(self):
        data = {key: var.get().strip() for key, var in self.entries.items()
                if key != "id"}

        required = ["name", "phone", "gmail", "dob", "doj", "role",
                    "gender", "salary"]
        for key in required:
            if not data.get(key):
                messagebox.showwarning("Missing information",
                                       f"Please enter {key.upper()}.")
                return None

        if not re.fullmatch(r"[0-9]{7,15}", data["phone"]):
            messagebox.showerror(
                "Invalid phone", "Phone must contain 7 to 15 digits only."
            )
            return None

        if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", data["gmail"]):
            messagebox.showerror("Invalid Gmail",
                                 "Please enter a valid email address.")
            return None

        if not self.valid_date(data["dob"], "DOB"):
            return None
        if not self.valid_date(data["doj"], "DOJ"):
            return None

        try:
            salary = float(data["salary"])
            if salary <= 0:
                raise ValueError
            data["salary"] = f"{salary:.2f}"
        except ValueError:
            messagebox.showerror("Invalid salary",
                                 "Salary must be a positive number.")
            return None

        return data

    def persist(self):
        try:
            save_employees(self.employees)
            return True
        except OSError as exc:
            messagebox.showerror("Save error",
                                 f"Could not save employee data.\n\n{exc}")
            return False

    def create_employee(self):
        data = self.get_form_data()
        if data is None:
            return

        data["id"] = self.next_id()
        self.employees.append(data)

        if self.persist():
            self.refresh_table()
            self.clear_form()
            self.status_var.set(f"Employee {data['id']} created successfully.")

    def update_employee(self):
        if self.selected_id is None:
            messagebox.showwarning("No selection",
                                   "Select an employee to update.")
            return

        data = self.get_form_data()
        if data is None:
            return

        employee = next(
            (item for item in self.employees
             if str(item.get("id")) == str(self.selected_id)), None
        )
        if employee is None:
            messagebox.showerror("Not found",
                                 "The selected employee no longer exists.")
            self.refresh_table()
            self.clear_form()
            return

        data["id"] = str(self.selected_id)
        old_data = employee.copy()
        employee.clear()
        employee.update(data)

        if self.persist():
            self.refresh_table()
            self.clear_form()
            self.status_var.set(f"Employee {data['id']} updated successfully.")
        else:
            employee.clear()
            employee.update(old_data)

    def delete_employee(self):
        if self.selected_id is None:
            messagebox.showwarning("No selection",
                                   "Select an employee to delete.")
            return

        employee = next(
            (item for item in self.employees
             if str(item.get("id")) == str(self.selected_id)), None
        )
        if employee is None:
            messagebox.showerror("Not found", "Employee was not found.")
            return

        confirmed = messagebox.askyesno(
            "Confirm deletion",
            f"Delete employee '{employee.get('name', '')}' "
            f"(ID: {self.selected_id})?\n\nThis cannot be undone."
        )
        if not confirmed:
            return

        original = self.employees[:]
        self.employees = [
            item for item in self.employees
            if str(item.get("id")) != str(self.selected_id)
        ]

        if self.persist():
            deleted_id = self.selected_id
            self.refresh_table()
            self.clear_form()
            self.status_var.set(f"Employee {deleted_id} deleted.")
        else:
            self.employees = original

    def clear_form(self):
        self.selected_id = None
        self.id_var.set("")
        for key, var in self.entries.items():
            if key != "id":
                var.set("")

        self.tree.selection_remove(self.tree.selection())
        self.update_button.configure(state="disabled")
        self.delete_button.configure(state="disabled")
        self.new_button.configure(state="normal")

    def on_select(self, _event=None):
        selection = self.tree.selection()
        if not selection:
            return

        values = self.tree.item(selection[0], "values")
        if not values:
            return

        employee_id = str(values[0])
        employee = next(
            (item for item in self.employees
             if str(item.get("id")) == employee_id), None
        )
        if employee is None:
            return

        self.selected_id = employee_id
        self.id_var.set(employee_id)

        for key, var in self.entries.items():
            if key != "id":
                var.set(str(employee.get(key, "")))

        self.update_button.configure(state="normal")
        self.delete_button.configure(state="normal")
        self.new_button.configure(state="normal")
        self.status_var.set(f"Selected employee ID: {employee_id}")

    def refresh_table(self, records=None):
        for item in self.tree.get_children():
            self.tree.delete(item)

        display_records = self.employees if records is None else records
        for employee in display_records:
            self.tree.insert("", "end", values=(
                employee.get("id", ""),
                employee.get("name", ""),
                employee.get("phone", ""),
                employee.get("gmail", ""),
                employee.get("dob", ""),
                employee.get("doj", ""),
                employee.get("role", ""),
                employee.get("gender", ""),
                employee.get("salary", ""),
            ))

    def search_employees(self):
        query = self.search_text.get().strip().lower()
        field = self.search_field.get().lower()
        if not query:
            self.view_all()
            return

        key_map = {
            "id": "id", "name": "name", "phone": "phone",
            "gmail": "gmail", "role": "role", "gender": "gender"
        }
        key = key_map[field]
        matches = [
            employee for employee in self.employees
            if query in str(employee.get(key, "")).lower()
        ]
        self.refresh_table(matches)
        self.status_var.set(f"{len(matches)} matching employee(s).")
        self.clear_selection_without_table_refresh()

    def clear_selection_without_table_refresh(self):
        self.selected_id = None
        self.id_var.set("")
        for key, var in self.entries.items():
            if key != "id":
                var.set("")
        self.update_button.configure(state="disabled")
        self.delete_button.configure(state="disabled")

    def view_all(self):
        self.search_text.set("")
        self.refresh_table()
        self.clear_form()
        self.status_var.set(f"Showing {len(self.employees)} employee(s).")


if __name__ == "__main__":
    root = tk.Tk()
    app = EmployeeManagementApp(root)
    root.mainloop()
