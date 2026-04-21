from functions.run_python_file import run_python_file

delimiter = "\n=================================================================================\n"

print(delimiter)
print(run_python_file("calculator", "main.py"))
print(delimiter)
print(run_python_file("calculator", "main.py", ["3 + 5"]))
print(delimiter)
print(run_python_file("calculator", "tests.py"))
print(delimiter)
print(run_python_file("calculator", "../main.py"))
print(delimiter)
print(run_python_file("calculator", "nonexistent.py"))
print(delimiter)
print(run_python_file("calculator", "lorem.txt"))
print(delimiter)