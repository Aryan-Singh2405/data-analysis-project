scores = {
    "aryan": "98",
    "riya": "75",
    "abhinav": "65",
    "pragyan": "56",
    "ronak": "89",
    "animesh": "43",
    "kartik": "33",
}

for name, score in scores.items():
  value = int(score)

  if 90 <= value <= 100:
    grade = "A"
  elif 80 <= value < 90:
    grade = "B"
  elif 70 <= value < 80:
    grade = "C"
  elif 60 <= value < 70:
    grade = "D"
  elif 50 <= value < 60:
    grade = "E"
  else:
    grade = "F"

  print(f"{name.capitalize()}: {grade}")


month = (input("Enter month: "))
if month == 'September' or month == 'October' or month == 'November':
    print("Month is Autumn")
elif month == 'December' or month == 'January' or month == 'February':
    print("Month is Winter")
elif month == 'March' or month == 'April' or month == 'May':
    print("Month is Spring")
elif month == 'June' or month == 'July' or month == 'August':
    print("Month is Summer")
else:
    print("type correct input")


fruits = ["banana", "orange", "mango", "lemon"]


typ = input("enter fruit name: ")

if typ in fruits:
    print(f"{typ} is already in the fruits")
else:
    fruits.append(typ)
    print(fruits)
