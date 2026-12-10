# Import modules for CSV files and the graphical interface.
import csv
import tkinter as tk
from tkinter import ttk, messagebox, filedialog


# ==================================================
# 1. STUDENT DATA
# ==================================================

# Store all student records while the program is running.
students = []


# ==================================================
# 2. STUDENT FUNCTIONS
# ==================================================

def add_student():
    # Read the form values and validate the numeric inputs.
    name = name_entry.get().strip()

    try:
        height = float(height_entry.get())
        weight = float(weight_entry.get())
    except ValueError:
        messagebox.showerror("Invalid input", "Please enter valid numbers for height and weight.")
        return

    if not name:
        messagebox.showwarning("Missing name", "Please enter the student's name.")
        return

    if height <= 0 or weight <= 0:
        messagebox.showerror("Invalid input", "Height and weight must be greater than zero.")
        return

    # Create a dictionary for the new student's information.
    student = {
        "name": name,
        "height": height,
        "weight": weight
    }
    students.append(student)

    name_entry.delete(0, tk.END)
    height_entry.delete(0, tk.END)
    weight_entry.delete(0, tk.END)

    refresh_table()
    update_dashboard()
    status_var.set(f"{name} was added successfully.")


def remove_selected_student():
    # Remove the row currently selected in the table.
    selected = student_table.selection()
    if not selected:
        messagebox.showinfo("Select a student", "Please select a student from the table first.")
        return

    index = int(selected[0])
    removed = students.pop(index)
    refresh_table()
    update_dashboard()
    status_var.set(f"{removed['name']} was removed.")


def refresh_table():
    # Rebuild the table and calculate each student's BMI.
    for item in student_table.get_children():
        student_table.delete(item)

    for index, student in enumerate(students):
        height_m = student["height"] / 100
        bmi = student["weight"] / (height_m ** 2)
        student_table.insert(
            "",
            tk.END,
            iid=str(index),
            values=(
                student["name"],
                f"{student['height']:.1f}",
                f"{student['weight']:.1f}",
                f"{bmi:.2f}"
            )
        )


# ==================================================
# 3. STATISTICS
# ==================================================

def calculate_statistics():
    # Calculate minimum, maximum, and average measurements.
    if not students:
        return None

    heights = [student["height"] for student in students]
    weights = [student["weight"] for student in students]

    return {
        "Max_height": max(heights),
        "Min_height": min(heights),
        "mean_height": sum(heights) / len(heights),
        "Max_weight": max(weights),
        "Min_weight": min(weights),
        "mean_weight": sum(weights) / len(weights)
    }


def update_dashboard():
    # Update the summary cards with the latest student data.
    stats = calculate_statistics()
    count_value.config(text=str(len(students)))

    if stats is None:
        avg_height_value.config(text="—")
        avg_weight_value.config(text="—")
        max_height_value.config(text="—")
        min_height_value.config(text="—")
        max_weight_value.config(text="—")
        min_weight_value.config(text="—")
        return

    avg_height_value.config(text=f"{stats['mean_height']:.1f} cm")
    avg_weight_value.config(text=f"{stats['mean_weight']:.1f} kg")
    max_height_value.config(text=f"{stats['Max_height']:.1f} cm")
    min_height_value.config(text=f"{stats['Min_height']:.1f} cm")
    max_weight_value.config(text=f"{stats['Max_weight']:.1f} kg")
    min_weight_value.config(text=f"{stats['Min_weight']:.1f} kg")


def show_statistics():
    # Display the calculated statistics in a message box.
    stats = calculate_statistics()
    if stats is None:
        messagebox.showinfo("Statistics", "There are no students to analyze yet.")
        return

    report = (
        f"Maximum height: {stats['Max_height']:.1f} cm\n"
        f"Minimum height: {stats['Min_height']:.1f} cm\n"
        f"Average height: {stats['mean_height']:.1f} cm\n\n"
        f"Maximum weight: {stats['Max_weight']:.1f} kg\n"
        f"Minimum weight: {stats['Min_weight']:.1f} kg\n"
        f"Average weight: {stats['mean_weight']:.1f} kg"
    )
    messagebox.showinfo("Student Statistics", report)


# ==================================================
# 4. BMI CALCULATION
# ==================================================

def show_bmi():
    # Calculate BMI for selected students, or for everyone if none are selected.
    selected = student_table.selection()

    if selected:
        indexes = [int(item) for item in selected]
        chosen_students = [students[index] for index in indexes]
    else:
        chosen_students = students

    if not chosen_students:
        messagebox.showinfo("BMI Analysis", "Add a student first.")
        return

    results = []
    for student in chosen_students:
        height_m = student["height"] / 100
        bmi = student["weight"] / (height_m ** 2)
        results.append(f"{student['name']}: BMI = {bmi:.2f}")

    messagebox.showinfo("BMI Analysis", "\n".join(results))


# ==================================================
# 5. CSV EXPORT
# ==================================================

def save_to_csv():
    # Export student records and their BMI values to a CSV file.
    if not students:
        messagebox.showinfo("Export CSV", "There are no student records to save.")
        return

    filename = filedialog.asksaveasfilename(
        title="Save student data",
        defaultextension=".csv",
        filetypes=[("CSV files", "*.csv")]
    )

    if not filename:
        return

    try:
        with open(filename, "w", newline="", encoding="utf-8-sig") as csvfile:
            fieldnames = ["name", "height_cm", "weight_kg", "bmi"]
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()

            for student in students:
                height_m = student["height"] / 100
                bmi = student["weight"] / (height_m ** 2)
                writer.writerow({
                    "name": student["name"],
                    "height_cm": student["height"],
                    "weight_kg": student["weight"],
                    "bmi": round(bmi, 2)
                })

        messagebox.showinfo("Export CSV", "Student data was saved successfully.")
        status_var.set(f"CSV saved: {filename}")
    except OSError as error:
        messagebox.showerror("Save error", f"Could not save the file:\n{error}")


# ==================================================
# 6. MAIN WINDOW
# ==================================================

# Create and configure the main application window.
root = tk.Tk()
root.title("Student Management Dashboard")
root.geometry("1050x760")
root.minsize(900, 650)
root.configure(bg="#F3F5F9")

style = ttk.Style()
try:
    style.theme_use("clam")
except tk.TclError:
    pass

style.configure(
    "Treeview",
    background="white",
    foreground="#263247",
    rowheight=32,
    fieldbackground="white",
    font=("Helvetica", 11)
)
style.configure(
    "Treeview.Heading",
    background="#E8EDF5",
    foreground="#263247",
    font=("Helvetica", 10, "bold"),
    padding=9
)
style.map("Treeview", background=[("selected", "#DCE8FF")],
          foreground=[("selected", "#172B4D")])

# ==================================================
# 7. HEADER
# ==================================================

header = tk.Frame(root, bg="#172B4D", padx=28, pady=22)
header.pack(fill="x")

tk.Label(
    header,
    text="STUDENT DASHBOARD",
    bg="#172B4D",
    fg="white",
    font=("Helvetica", 21, "bold")
).pack(anchor="w")

tk.Label(
    header,
    text="Student records, statistics and BMI analysis",
    bg="#172B4D",
    fg="#C8D5E8",
    font=("Helvetica", 11)
).pack(anchor="w", pady=(5, 0))

# ==================================================
# 8. DASHBOARD SUMMARY CARDS
# ==================================================

cards_frame = tk.Frame(root, bg="#F3F5F9", padx=22, pady=18)
cards_frame.pack(fill="x")


def make_card(parent, title, initial_value):
    # Create one dashboard card and return its value label for later updates.
    card = tk.Frame(parent, bg="white", padx=16, pady=13,
                    highlightbackground="#E1E6EF", highlightthickness=1)
    tk.Label(card, text=title, bg="white", fg="#718096",
             font=("Helvetica", 10, "bold")).pack(anchor="w")
    value = tk.Label(card, text=initial_value, bg="white", fg="#172B4D",
                     font=("Helvetica", 17, "bold"))
    value.pack(anchor="w", pady=(8, 0))
    return card, value


# Define the labels and starting values for the dashboard cards.
card_specs = [
    ("Students", "0"),
    ("Average height", "—"),
    ("Average weight", "—"),
    ("Max height", "—"),
    ("Min height", "—"),
    ("Max weight", "—"),
    ("Min weight", "—")
]

card_values = []
for column, (title, initial) in enumerate(card_specs):
    card, value = make_card(cards_frame, title, initial)
    card.grid(row=0, column=column, sticky="nsew", padx=5, pady=3)
    cards_frame.grid_columnconfigure(column, weight=1)
    card_values.append(value)

count_value, avg_height_value, avg_weight_value, max_height_value, min_height_value, max_weight_value, min_weight_value = card_values

# ==================================================
# 9. MAIN CONTENT AREA
# ==================================================

content = tk.Frame(root, bg="#F3F5F9", padx=27, pady=5)
content.pack(fill="both", expand=True)

# Build the form used to enter a student's details.
entry_panel = tk.Frame(content, bg="white", padx=18, pady=16,
                       highlightbackground="#E1E6EF", highlightthickness=1)
entry_panel.pack(fill="x", pady=(0, 14))

tk.Label(entry_panel, text="Add New Student", bg="white", fg="#172B4D",
         font=("Helvetica", 14, "bold")).grid(row=0, column=0, columnspan=6,
                                               sticky="w", pady=(0, 12))

tk.Label(entry_panel, text="Name", bg="white", fg="#526176").grid(row=1, column=0, sticky="w")
tk.Label(entry_panel, text="Height (cm)", bg="white", fg="#526176").grid(row=1, column=2, sticky="w")
tk.Label(entry_panel, text="Weight (kg)", bg="white", fg="#526176").grid(row=1, column=4, sticky="w")

name_entry = ttk.Entry(entry_panel, width=25, font=("Helvetica", 11))
height_entry = ttk.Entry(entry_panel, width=16, font=("Helvetica", 11))
weight_entry = ttk.Entry(entry_panel, width=16, font=("Helvetica", 11))

name_entry.grid(row=2, column=0, padx=(0, 12), sticky="ew", ipady=5)
height_entry.grid(row=2, column=2, padx=(0, 12), sticky="ew", ipady=5)
weight_entry.grid(row=2, column=4, padx=(0, 12), sticky="ew", ipady=5)

add_button = tk.Button(
    entry_panel, text="＋  Add Student", command=add_student,
    bg="#315EBD", fg="white", activebackground="#254B9B",
    activeforeground="white", relief="flat", padx=15, pady=8,
    font=("Helvetica", 10, "bold"), cursor="hand2"
)
add_button.grid(row=2, column=5, sticky="ew")

# Build the table that displays all student records.
table_panel = tk.Frame(content, bg="white", padx=18, pady=15,
                       highlightbackground="#E1E6EF", highlightthickness=1)
table_panel.pack(fill="both", expand=True)

table_title_row = tk.Frame(table_panel, bg="white")
table_title_row.pack(fill="x", pady=(0, 10))

tk.Label(table_title_row, text="Students Overview", bg="white", fg="#172B4D",
         font=("Helvetica", 14, "bold")).pack(side="left")

tk.Label(table_title_row, text="Select a row to analyze or remove",
         bg="white", fg="#8793A5", font=("Helvetica", 9)).pack(side="right")

columns = ("name", "height", "weight", "bmi")
student_table = ttk.Treeview(table_panel, columns=columns, show="headings",
                             selectmode="extended")

student_table.heading("name", text="STUDENT NAME")
student_table.heading("height", text="HEIGHT (CM)")
student_table.heading("weight", text="WEIGHT (KG)")
student_table.heading("bmi", text="BMI")

student_table.column("name", width=300, anchor="w")
student_table.column("height", width=170, anchor="center")
student_table.column("weight", width=170, anchor="center")
student_table.column("bmi", width=150, anchor="center")

scrollbar = ttk.Scrollbar(table_panel, orient="vertical", command=student_table.yview)
student_table.configure(yscrollcommand=scrollbar.set)
student_table.pack(side="left", fill="both", expand=True)
scrollbar.pack(side="right", fill="y")

# ==================================================
# 10. ACTION BUTTONS
# ==================================================

actions = tk.Frame(content, bg="#F3F5F9", pady=14)
actions.pack(fill="x")

def make_action_button(parent, text, command, color):
    # Create a reusable button with a consistent style.
    return tk.Button(
        parent, text=text, command=command,
        bg=color, fg="white", activebackground=color,
        activeforeground="white", relief="flat",
        padx=14, pady=10, font=("Helvetica", 10, "bold"),
        cursor="hand2"
    )

make_action_button(actions, "Statistics", show_statistics, "#315EBD").pack(side="left", padx=(0, 8))
make_action_button(actions, "BMI Analysis", show_bmi, "#168477").pack(side="left", padx=8)
make_action_button(actions, "Export CSV", save_to_csv, "#58677D").pack(side="left", padx=8)
make_action_button(actions, "Remove Selected", remove_selected_student, "#B84A54").pack(side="right")

# ==================================================
# 11. STATUS BAR
# ==================================================

# Show short messages about the latest program action.
status_var = tk.StringVar(value="Ready. Add a student to get started.")
status_bar = tk.Label(root, textvariable=status_var, anchor="w",
                      bg="#E8EDF5", fg="#526176",
                      padx=20, pady=8, font=("Helvetica", 9))
status_bar.pack(fill="x")

# ==================================================
# 12. RUN APPLICATION
# ==================================================

# Refresh the dashboard and start the Tkinter event loop.
update_dashboard()
root.mainloop()
