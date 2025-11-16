# goals/ai/predict_completion.py
import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression

def predict_completion(goal):
    progress_data = goal.progress_set.all().order_by('date_logged')
    if len(progress_data) < 2:
        return None

    dates = [pd.to_datetime(p.date_logged) for p in progress_data]
    percents = [p.progress for p in progress_data]

    X = np.array([d.toordinal() for d in dates]).reshape(-1, 1)
    y = np.array(percents)

    model = LinearRegression()
    model.fit(X, y)

    deadline_ord = goal.deadline.toordinal()
    predicted_percent = model.predict(np.array([[deadline_ord]]))[0]

    return round(predicted_percent, 2)
