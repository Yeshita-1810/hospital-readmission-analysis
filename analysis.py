#hospital-readmission-analysis
"""Hospital readmission analysis using Python and SQL.

The data is synthetic (randomly generated) and describes no real patients.
"""

import random
import sqlite3

import matplotlib
matplotlib.use("Agg")  # save charts to files without opening a window
import matplotlib.pyplot as plt
import pandas as pd


def make_data(n=1000, seed=42):
    """Create a made-up table of hospital admissions."""
    rng = random.Random(seed)
    departments = ["Cardiology", "Neurology", "Orthopaedics", "General Medicine"]
    rows = []
    for patient_id in range(1, n + 1):
        age = rng.randint(18, 90)
        department = rng.choice(departments)
        stay_days = rng.randint(1, 14)
        follow_up = rng.choice(["Yes", "No"])

        # Assumed rule: older patients and those without follow-up return more often
        risk = 0.10
        if age >= 60:
            risk += 0.10
        if follow_up == "No":
            risk += 0.10
        readmitted = 1 if rng.random() < risk else 0

        rows.append((patient_id, age, department, stay_days, follow_up, readmitted))

    columns = ["patient_id", "age", "department", "stay_days", "follow_up", "readmitted"]
    return pd.DataFrame(rows, columns=columns)


QUERIES = {
    "department": """
        SELECT department,
               COUNT(*) AS patients,
               ROUND(AVG(stay_days), 1) AS avg_stay_days,
               ROUND(100.0 * AVG(readmitted), 1) AS readmission_pct
        FROM admissions
        GROUP BY department
        ORDER BY readmission_pct DESC
    """,
    "age_group": """
        SELECT CASE WHEN age >= 60 THEN '60 and above' ELSE 'Under 60' END AS age_group,
               COUNT(*) AS patients,
               ROUND(100.0 * AVG(readmitted), 1) AS readmission_pct
        FROM admissions
        GROUP BY age_group
        ORDER BY readmission_pct DESC
    """,
    "follow_up": """
        SELECT follow_up,
               COUNT(*) AS patients,
               ROUND(100.0 * AVG(readmitted), 1) AS readmission_pct
        FROM admissions
        GROUP BY follow_up
        ORDER BY readmission_pct DESC
    """,
}


def main():
    data = make_data()
    data.to_csv("admissions.csv", index=False)

    connection = sqlite3.connect(":memory:")
    data.to_sql("admissions", connection, index=False)

    for name, query in QUERIES.items():
        result = pd.read_sql_query(query, connection)
        print(f"\nReadmission by {name}")
        print(result.to_string(index=False))

        ax = result.plot.bar(x=name, y="readmission_pct", legend=False)
        ax.set_title(f"Readmission rate by {name} (synthetic data)")
        ax.set_xlabel("")
        ax.set_ylabel("Readmitted (%)")
        plt.tight_layout()
        plt.savefig(f"chart_{name}.png", dpi=150)
        plt.close()

    connection.close()


if __name__ == "__main__":
    main()
