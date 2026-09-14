def calculate_bmr(height, weight, age, gender):

    if gender.lower() == "male":
        bmr = 10 * weight + 6.25 * height - 5 * age + 5
    elif gender.lower() == "female":
        bmr = 10 * weight + 6.25 * height - 5 * age - 161
    else:
        return None

    return round(bmr, 2)


def calculate_daily_calories(bmr, activity_level):

    if activity_level.lower() == "sedentary":
        return round(1.2 * bmr, 2)

    elif activity_level.lower() == "light":
        return round(1.37 * bmr, 2)

    elif activity_level.lower() == "moderate":
        return round(1.55 * bmr, 2)

    elif activity_level.lower() == "very-active":
        return round(1.75 * bmr, 2)

    else:
        return None


def calories_target_daily(daily_calories, goal):

    if goal.lower() == "weight-loss":
        return round(daily_calories - 300, 2)

    elif goal.lower() == "weight-maintenance":
        return round(daily_calories, 2)

    elif goal.lower() == "weight-gain":
        return round(daily_calories + 300, 2)

    else:
        return None


def calculate_protein_requirement(weight, goal, activity_level):

    goal = goal.lower()
    activity_level = activity_level.lower()

    if goal == "weight-loss":
        protein_per_kg = 1.6

    elif goal == "weight-gain":
        protein_per_kg = 1.4

    elif goal == "weight-maintenance":
        protein_per_kg = 1.2

    else:
        return None

    if activity_level == "moderate":
        protein_per_kg += 0.2

    elif activity_level == "very-active":
        protein_per_kg += 0.4

    protein = weight * protein_per_kg

    return round(protein, 2)


