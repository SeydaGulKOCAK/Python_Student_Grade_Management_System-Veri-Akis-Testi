"""
add student
update student
delete student
view student
search student
sort student
Find topper
calculate average
exit
"""

student_grades={  }

#Add a student
def add_student(name,grade):
    student_grades[name]=grade
    print(f"Added {name} with a {grade}")

#Update a student
def update_student(name,grade):
    if name in student_grades:
        student_grades[name]=grade
        print(f"{name} with marks are updated {grade}")
    else:
        print(f"{name} is not found!")

#delete a student
def del_student(name,grade):
    if name in student_grades:
        del student_grades[name]
        print(f"{name} has been successfully deleted")
    else:
        print(f"{name} is not found!")

#view number students with their marks
def display_all_students():
    if student_grades:
        for name,grade in student_grades.items():
            print(f"{name} : {grade}")
    else:
        print("No students found yet!")

#search students
def search_students():
    name=input("Enter the name of the student:")

    if name in student_grades:
        print(f"Student {name} is found")
    else:
        print(f"Student {name} is not found!")

#Sort students
def sort_students():
        choice=input("Sort by name or grade:").strip().lower()

        if choice=="name":
            sorted_students=sorted(student_grades.items())

            print("Students sorted by name:")
            for name,grade in sorted_students:
                print(name,grade)

        elif choice=="grade":
            sorted_students=sorted(student_grades.items(),key=lambda x:x[1])

            print("Students sorted by grades:")
            for name,grade in sorted_students:
                print(name,grade)

        else:
            print("Invalid choice")

#Find topper
def find_topper():
    #max(student_grades.items(),key=lambda x:x[1])
    print("Topper name is:",max(student_grades.items(),key=lambda x:x[1]))   

#Calculate average marks of the students
def average_marks():
    average=sum(student_grades.values())//len(student_grades)
    print(f"Average grade is: {average}")

#main function
def main():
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

        choice=int(input("Enter your choice:"))

        if choice==1:
            name=input("Enter the name of the student:")
            grade=int(input("Enter the grade of the student:"))
            add_student(name,grade)

        elif choice==2:
            name=input("Enter the name of the student:")
            grade=int(input("Enter the grade of the student:"))
            update_student(name,grade)

        elif choice==3:
            name=input("Enter the name of the student:")
            del_student(name,grade)

        elif choice==4:
            display_all_students()

        elif choice==5:
            search_students()

        elif choice==6:
            sort_students()

        elif choice==7:
            find_topper()

        elif choice==8:
            average_marks()

        elif choice==9:
            print("Closing the program")
            break

        else:
            print("Invalid choice")
main()