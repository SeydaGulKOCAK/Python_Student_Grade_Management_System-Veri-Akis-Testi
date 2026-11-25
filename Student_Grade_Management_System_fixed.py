"""
Student Grade Management System (veri akış testi sonrası düzeltilmiş sürüm).

Kaynak: https://github.com/vaishnavi-142006/Python_Student_Grade_Management_System

Düzeltilen bulgular:
    A1 (UR) - main içinde 'grade' tanımlanmadan del_student'a gönderiliyordu.
    A2 (DU) - del_student içindeki 'grade' parametresi hiç kullanılmıyordu.
    A3      - Boş sözlükte ortalama alınınca ZeroDivisionError.
    A4      - Boş sözlükte en yüksek not aranınca ValueError.
    A5 (DD) - Aynı isimle tekrar ekleme eski notu kullanılmadan siliyordu.
    B1      - Ortalama tam sayı bölmesiyle (//) hesaplanıyordu.
    B2      - Sayı yerine harf girilince program ValueError ile çöküyordu.
"""

student_grades = {}


def read_int(prompt):
    """Read an integer from input; ask again on invalid input (B2 fixed)."""
    while True:
        value = input(prompt)
        try:
            return int(value)
        except ValueError:
            print("Please enter a valid number!")


def add_student(name, grade):
    """Add a new student (A5 fixed: an existing grade is not overwritten)."""
    if name in student_grades:
        print(f"{name} already exists! Use Update Student instead.")
        return
    student_grades[name] = grade
    print(f"Added {name} with a {grade}")


def update_student(name, grade):
    """Update an existing student's grade."""
    if name in student_grades:
        student_grades[name] = grade
        print(f"{name} with marks are updated {grade}")
    else:
        print(f"{name} is not found!")


def del_student(name):
    """Delete a student by name (A1 & A2 fixed: unused 'grade' removed)."""
    if name in student_grades:
        del student_grades[name]
        print(f"{name} has been successfully deleted")
    else:
        print(f"{name} is not found!")


def display_all_students():
    """Display all students and their grades."""
    if student_grades:
        for name, grade in student_grades.items():
            print(f"{name} : {grade}")
    else:
        print("No students found yet!")


def search_students():
    """Search for a student by name."""
    name = input("Enter the name of the student:")
    if name in student_grades:
        print(f"Student {name} is found")
    else:
        print(f"Student {name} is not found!")


def sort_students():
    """Sort students by name or grade."""
    choice = input("Sort by name or grade:").strip().lower()
    if choice == "name":
        sorted_students = sorted(student_grades.items())
        print("Students sorted by name:")
        for name, grade in sorted_students:
            print(name, grade)
    elif choice == "grade":
        sorted_students = sorted(student_grades.items(), key=lambda x: x[1])
        print("Students sorted by grades:")
        for name, grade in sorted_students:
            print(name, grade)
    else:
        print("Invalid choice")


def find_topper():
    """Find the student with the highest grade (A4 fixed: empty dict check)."""
    if not student_grades:
        print("No students found yet!")
        return
    print("Topper name is:", max(student_grades.items(), key=lambda x: x[1]))


def average_marks():
    """Calculate average marks (A3 fixed: empty dict check, B1 fixed: / instead of //)."""
    if not student_grades:
        print("No students found yet!")
        return
    average = sum(student_grades.values()) / len(student_grades)
    print(f"Average grade is: {average}")


def main():
    """Run the main menu loop."""
    while True:
        print("\n=====Student Grade Management System=====")
        print("1.Add Student")
        print("2.Update Student")
        print("3.Delete Student")
        print("4.View Student")
        print("5.Search Student")
        print("6.Sort Students")
        print("7.Find Topper")
        print("8.Calculate Average Marks of Students")
        print("9.Exit")

        choice = read_int("Enter your choice:")

        if choice == 1:
            name = input("Enter the name of the student:")
            grade = read_int("Enter the grade of the student:")
            add_student(name, grade)
        elif choice == 2:
            name = input("Enter the name of the student:")
            grade = read_int("Enter the grade of the student:")
            update_student(name, grade)
        elif choice == 3:
            name = input("Enter the name of the student:")
            del_student(name)
        elif choice == 4:
            display_all_students()
        elif choice == 5:
            search_students()
        elif choice == 6:
            sort_students()
        elif choice == 7:
            find_topper()
        elif choice == 8:
            average_marks()
        elif choice == 9:
            print("Closing the program")
            break
        else:
            print("Invalid choice")


if __name__ == "__main__":
    main()
