
# Day 1: Student Data Analysis

students = ["Ravi", "Sita", "Arun", "Priya", "Kiran"]
marks = [85, 92, 76, 89, 68]

# Calculate average marks
average = sum(marks) / len(marks)

# Find highest and lowest marks
highest = max(marks)
lowest = min(marks)

# Display analysis
print("STUDENT DATA ANALYSIS")
print("---------------------")
print("Total Students:", len(students))
print("Average Marks:", average)
print("Highest Marks:", highest)
print("Lowest Marks:", lowest)

print("\nSTUDENT PERFORMANCE")

for i in range(len(students)):
    print(students[i], ":", marks[i])
