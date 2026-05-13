from sklearn.tree import DecisionTreeClassifier
import numpy as np

# TRAINING DATA

# [attendance, study_hours, marks]

X = np.array([

    [95, 5, 90],
    [90, 4, 85],
    [85, 3, 80],
    [80, 3, 75],
    [75, 2, 65],
    [70, 2, 60],
    [65, 1, 50],
    [60, 1, 45]

])

# OUTPUT LABELS

y = np.array([

    "Excellent",
    "Excellent",
    "Excellent",
    "Average",
    "Average",
    "Average",
    "Needs Improvement",
    "Needs Improvement"

])

# TRAIN MODEL

model = DecisionTreeClassifier()

model.fit(X, y)

# PREDICTION FUNCTION

def predict_performance(attendance, study_hours, marks):

    prediction = model.predict([[
        attendance,
        study_hours,
        marks
    ]])

    return prediction[0]