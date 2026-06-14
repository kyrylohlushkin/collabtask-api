import os
import csv
import numpy as np
from sklearn.linear_model import LinearRegression
from typing import List, Dict, Tuple
from app.ml.dataset_generator import generate_industry_dataset


def train_developer_models(history_tasks = List[Dict]) -> Tuple[Dict, Dict]:
    developer_models = {}
    users_history = {}
    global_X, global_y = [], []

    # Write data into users_history, if uid still not there
    for t in history_tasks:
        uid = t['assignee_id']
        if uid not in users_history:
            users_history[uid] = {'X': [], 'y': []}

        users_history[uid]['X'].append(t['estimated_hours'])
        users_history[uid]['y'].append(t['actual_hours'])

        global_X.append(t['estimated_hours'])
        global_y.append(t['actual_hours'])

    # Personal model training
    for uid, data in users_history.items():
        X = np.array(data['X']).reshape(-1, 1)
        y = np.array(data['y'])

        if len(X) >= 2:
            model = LinearRegression()
            model.fit(X, y)
            residuals = y - model.predict(X)
            if len(residuals) > 1:
                std_dev = np.std(residuals)
            else:
                std_dev = 1.0
            developer_models[uid] = {'model': model, 'std_dev': std_dev}

    g_model = LinearRegression()

    if global_X:
        X_train = np.array(global_X).reshape(-1, 1)
        y_train = np.array(global_y)
        g_model.fit(X_train, y_train)
        residuals = y_train - g_model.predict(X_train)
        if len(residuals) > 1:
            g_std = np.std(residuals)
        else:
            g_std = 2.5
    else:
        csv_path = generate_industry_dataset()

        ind_X, ind_y = [], []
        with open(csv_path, mode='r', encoding='utf-8') as f:
            reader = csv.reader(f)
            next(reader)
            for row in reader:
                ind_X.append(float(row[1]))
                ind_y.append(float(row[2]))

        X_train = np.array(ind_X).reshape(-1, 1)
        y_train = np.array(ind_y)
        g_model.fit(X_train, y_train)
        residuals = y_train - g_model.predict(X_train)
        if len(residuals) > 1:
            g_std = np.std(residuals)
        else:
            g_std = 3.5
        default_model = {'model': g_model, 'std_dev': g_std}
        return developer_models, default_model
