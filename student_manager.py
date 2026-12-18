"""Student Record Management System
Module 02 - Functions, Files & Exception Handling

Features:
- CRUD operations (Create, Read, Update, Delete) on student records
- Persistent storage in CSV or JSON (user can switch)
- Functions with parameters/return values, lambda, list comprehensions
- try / except / else / finally based error handling and logging
"""

import csv
import json
import logging
import os

# ---------- Configuration ----------
DATA_DIR = os.path.dirname(os.path.abspath(__file__))
CSV_FILE = os.path.join(DATA_DIR, "students.csv")
JSON_FILE = os.path.join(DATA_DIR, "students.json")
FIELDS = ["id", "name", "age", "course", "marks"]

logging.basicConfig(
    filename=os.path.join(DATA_DIR, "app.log"),
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
)

# Lambda functions
grade_of = lambda m: ("A" if m >= 90 else "B" if m >= 75 else
                      "C" if m >= 60 else "D" if m >= 40 else "F")
sort_by_marks = lambda records: sorted(records, key=lambda s: s["marks"], reverse=True)


# ---------- File handling ----------
def load_csv(path=CSV_FILE):
    """Read students from a CSV file and return a list of dicts."""
    students = []
    try:
        with open(path, newline="", encoding="utf-8") as f:
            for row in csv.DictReader(f):
                students.append({
                    "id": int(row["id"]),
                    "name": row["name"],
                    "age": int(row["age"]),
                    "course": row["course"],
                    "marks": float(row["marks"]),
                })
    except FileNotFoundError:
        logging.warning("CSV file not found, starting empty")
    except (ValueError, KeyError) as e:
        logging.error("Corrupt CSV data: %s", e)
        print("Warning: CSV file is corrupted. Starting with empty records.")
    return students


def save_csv(students, path=CSV_FILE):
    """Write students to a CSV file."""
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(students)


def load_json(path=JSON_FILE):
    """Read students from a JSON file and return a list of dicts."""
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        logging.warning("JSON file not found, starting empty")
    except json.JSONDecodeError as e:
        logging.error("Corrupt JSON data: %s", e)
        print("Warning: JSON file is corrupted. Starting with empty records.")
    return []


def save_json(students, path=JSON_FILE):
    """Write students to a JSON file."""
    with open(path, "w", encoding="utf-8") as f:
        json.dump(students, f, indent=4)


def load_data(fmt):
    return load_csv() if fmt == "csv" else load_json()


def save_data(students, fmt):
    """Save with try/except/finally so errors never crash the app."""
    try:
        save_csv(students) if fmt == "csv" else save_json(students)
    except OSError as e:
        logging.error("Save failed: %s", e)
        print(f"Error saving data: {e}")
    else:
        logging.info("Saved %d records to %s", len(students), fmt)
    finally:
        pass  # place for cleanup (e.g. releasing locks) if extended


# ---------- Input helpers ----------
def read_int(prompt, min_val=None, max_val=None):
    """Keep asking until a valid integer in range is entered."""
    while True:
        try:
            value = int(input(prompt))
            if (min_val is not None and value < min_val) or \
               (max_val is not None and value > max_val):
                raise ValueError("out of range")
            return value
        except ValueError:
            print("Invalid input. Please enter a valid number.")


def read_float(prompt, min_val=0, max_val=100):
    while True:
        try:
            value = float(input(prompt))
            if not min_val <= value <= max_val:
                raise ValueError
            return value
        except ValueError:
            print(f"Enter a number between {min_val} and {max_val}.")


def read_text(prompt):
    while True:
        value = input(prompt).strip()
        if value:
            return value
        print("This field cannot be empty.")


# ---------- CRUD ----------
def find_student(students, sid):
    """Return the student with the given id, or None."""
    return next((s for s in students if s["id"] == sid), None)


def next_id(students):
    return max((s["id"] for s in students), default=0) + 1


def add_student(students, name, age, course, marks):
    """CREATE: add a new student and return the new record."""
    record = {"id": next_id(students), "name": name, "age": age,
              "course": course, "marks": marks}
    students.append(record)
    return record


def update_student(students, sid, **changes):
    """UPDATE: change given fields of a student. Returns True if found."""
    student = find_student(students, sid)
    if student is None:
        return False
    student.update({k: v for k, v in changes.items() if v is not None})
    return True


def delete_student(students, sid):
    """DELETE: remove a student by id. Returns True if removed."""
    student = find_student(students, sid)
    if student is None:
        return False
    students.remove(student)
    return True


def search_students(students, keyword):
    """READ: list comprehension search by name or course."""
    k = keyword.lower()
    return [s for s in students if k in s["name"].lower() or k in s["course"].lower()]


def display(records):
    if not records:
        print("No records found.")
        return
    print(f"\n{'ID':<5}{'Name':<20}{'Age':<6}{'Course':<18}{'Marks':<8}Grade")
    print("-" * 64)
    for s in records:
        print(f"{s['id']:<5}{s['name']:<20}{s['age']:<6}{s['course']:<18}"
              f"{s['marks']:<8}{grade_of(s['marks'])}")
    print()


# ---------- Menu ----------
def choose_format():
    choice = input("Storage format - (1) CSV  (2) JSON [default 1]: ").strip()
    return "json" if choice == "2" else "csv"


def menu():
    print("""
===== Student Record Management System =====
1. Add student
2. View all students
3. Search student
4. Update student
5. Delete student
6. Show toppers (sorted by marks)
7. Convert storage (CSV <-> JSON)
8. Exit""")


def main():
    fmt = choose_format()
    students = load_data(fmt)
    print(f"Loaded {len(students)} record(s) from {fmt.upper()}.")

    while True:
        menu()
        try:
            choice = input("Enter choice: ").strip()

            if choice == "1":
                rec = add_student(
                    students,
                    read_text("Name: "),
                    read_int("Age: ", 1, 120),
                    read_text("Course: "),
                    read_float("Marks (0-100): "),
                )
                save_data(students, fmt)
                print(f"Student added with ID {rec['id']}.")

            elif choice == "2":
                display(students)

            elif choice == "3":
                display(search_students(students, read_text("Search keyword: ")))

            elif choice == "4":
                sid = read_int("Student ID to update: ")
                if find_student(students, sid) is None:
                    print("Student not found.")
                    continue
                print("Press Enter to keep the current value.")
                name = input("New name: ").strip() or None
                course = input("New course: ").strip() or None
                age_in = input("New age: ").strip()
                marks_in = input("New marks: ").strip()
                try:
                    age = int(age_in) if age_in else None
                    marks = float(marks_in) if marks_in else None
                except ValueError:
                    print("Invalid number entered. Update cancelled.")
                    continue
                update_student(students, sid, name=name, course=course,
                               age=age, marks=marks)
                save_data(students, fmt)
                print("Student updated.")

            elif choice == "5":
                sid = read_int("Student ID to delete: ")
                if delete_student(students, sid):
                    save_data(students, fmt)
                    print("Student deleted.")
                else:
                    print("Student not found.")

            elif choice == "6":
                display(sort_by_marks(students)[:3])

            elif choice == "7":
                other = "json" if fmt == "csv" else "csv"
                save_data(students, other)
                fmt = other
                print(f"Data converted. Now using {fmt.upper()}.")

            elif choice == "8":
                print("Goodbye!")
                break

            else:
                print("Invalid choice. Try 1-8.")

        except (KeyboardInterrupt, EOFError):
            print("\nExiting safely.")
            break
        except Exception as e:  # last-resort handler, logged for debugging
            logging.exception("Unexpected error: %s", e)
            print(f"Something went wrong: {e}")


if __name__ == "__main__":
    main()
