

def main():
    print("Welcome to the Zoo Food Supply Calculator!")
    Name_zoo()
    #print(calculate_food_supply_zoo(5, 10))
    print(calculate_food_supply_zoo_one_month())


def calculate_food_supply_zoo(numBears, kgPerBear):
    return numBears * kgPerBear

def Name_zoo():
    name =  str(input("Enter the name of the zoo: "))
    print(f"The name of the zoo is {name}")

def calculate_food_supply_zoo_one_month():
    numBears = int(input("Enter the number of bears: "))
    kgPerBear = float(input("Enter the number of kg per bear: "))
    return round(calculate_food_supply_zoo(numBears, kgPerBear) * 30, 2)
#:.2f == round to 2 decimal places


if __name__ == "__main__":
    main()