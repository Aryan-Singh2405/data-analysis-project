dog = {'name':'DOGESH_BHAI', 'color':'BLACK', 'breed':'INDI', 'legs':'4', 'age':'2'}
student = {'first_name':'Aryan', 'last_name':'Singh', 'gender':'MALE', 'age':'22', 'marital status':'not married', 'skills':['python','sql'], 'country':'India', 'city':'Chandigarh' , 'address':'114 victory street'}
print(len(student))
print(student['skills'])
print(type(student['skills']))
student['skills'] = ['python','sql', 'data science', 'dbms']
print(student['skills'])
keys = student.keys()
print(keys)
values = student.values()
print(values)
tuple_list = list(student.items())
print(tuple_list)
del dog['age']
print(dog)
del student
print(student)