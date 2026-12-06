# number = int(input('Enter a number: '))
# while number < 0 or number > 10:
#     print("Please enter a number between 0 and 10.")
#     number = int(input('Enter a number: '))
#
# print(f"{number} is valid")

# no = 100
# while no > 0:
#     print(no)
#     no //=2


def greeet(first_name, last_name):
    print(f'hiiii {first_name} {last_name}')
    print('welcome')


greeet('aryan', 'singh')


def multiply(*numbers):
    product = 1
    for number in numbers:
        product = product * number
    return product


print(multiply(*[1, 2, 3, 4, 5, 6]))


def save_user(**user):
    print(user)


save_user(**{'first_name': 'John', 'last_name': 'Doe'})
