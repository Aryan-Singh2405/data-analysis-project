age = int(input("What is your age?"))
if age >= 18:
    print("You can drive")
else:
    print("You can not drive")

my_age = int(input("What is my age?"))
your_age = int(input("What is your age?"))
if my_age > your_age:
    print(f"i am {my_age-your_age} years older than you")
elif my_age == your_age:
    print("we both have same age")
else:
    print(f"you am {your_age-my_age} older than you")



a = int(input("Enter a number"))
b = int(input("Enter another number"))
if a > b:
    print(a,f"is greater than {b}")
elif a < b:
    print(b,f"is greater than {a}")
else:
    print("both are equal")
