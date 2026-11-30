ages = [19, 22, 19, 24, 20, 25, 26, 24, 25, 24]

# Sort the list first so the median calculation is accurate
ages.sort()

min_age = min(ages)
max_age = max(ages)
added_age = min_age + max_age
median_age = int((ages[4] + ages[5]) / 2)
average_age = int(sum(ages) / len(ages))

# Converts the range object into a list of numbers (or use max_age - min_age for the numeric spread)
range_of_ages = list(range(min_age, max_age + 1))

compare = [min_age, max_age, added_age, median_age, average_age, range_of_ages]
print("Comparison list:", compare)

# Define the lists without int(), sort them first, then print
min_avg = [min_age, average_age]
max_avg = [max_age, average_age]

min_avg.sort()
max_avg.sort()

print("Min and Avg sorted:", min_avg)
print("Max and Avg sorted:", max_avg)
