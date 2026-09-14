def calculate_bmi(weight,height):
    print(f"Enter your weight in kg and height in meters: {weight}, {height}")
   
    if height <=0 or  weight <=0:
        return "height and weight must be greater than 0"
    else:
        bmi = weight / (height ** 2)
        return round(bmi,2)

    