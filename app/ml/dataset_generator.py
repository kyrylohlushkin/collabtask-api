import os
import csv
import random
import numpy as np


def generate_industry_dataset(filename: str = "industry_history.csv", num_tasks: int = 5000):
    current_dir = os.path.dirname(os.path.abspath(__file__))
    file_path = os.path.join(current_dir, filename)

    if os.path.exists(file_path):
        return file_path

    with open (file_path, mode="w", newline="", encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(["assignee_id", "estimated_hours", "actual_hours"])

        for _ in range(num_tasks):
            assignee_id = random.randint(1000, 1020)

            est = round(max(1.0, random.expovariate(1/12)), 1)
            if est > 80:
                est = 80.0

            elif est <= 4:
                bias = 1.6
                noise = np.random.normal(0, 1.2)

            elif est <= 16:
                bias = 1.25
                noise = np.random.normal(0, 3.0)

            else:
                bias = 1.15
                noise = np.random.normal(0, 8.0)

            act = (est * bias) + noise
            act = max(0.15, round(act, 1))
            writer.writerow([assignee_id, est, act])

        print(f"DataSet succesfully generated: {file_path}")
        return file_path


if __name__ == '__main__':
    generate_industry_dataset()
