# SQL Query Type Detection + Execution Accuracy Prediction

This project implements a lightweight safety layer for AI-generated SQL queries.  
It uses **rule-based logic** to detect the SQL type and a **PyTorch regression model** to predict how likely the query is to execute successfully.

The system ultimately decides whether the SQL should be executed or blocked.

---

## 1. Intent

The pipeline answers two questions:

### 1) What type of SQL query is this?
Using rule-based detection:
- JOIN present → **join**
- GROUP BY / HAVING → **complex**
- Else → **simple**

### 2) How likely is the query to run successfully?
A small neural network predicts an **execution accuracy score** (0–100) from simple numeric SQL features.

### Execution Rule
If `accuracy > 85` → **ALLOW EXECUTION**  
Else → **BLOCK EXECUTION**

---

## 2. How the Code Works

Execution starts from:

if name == "__main__":(main.py line 116)


The pipeline performs:

1. **Load dataset – `load_dataset()` (main.py line 7)**  
   - Reads `sql_dataset.csv`  
   - Returns a DataFrame with: `sql`, `type`, `accuracy`

2. **Convert SQL to numeric features – `extract_features()` (main.py line 12)**  
   - Takes a raw SQL string  
   - Extracts 8 features: presence of JOIN / GROUP BY / ORDER BY / WHERE, join count, from count, ON clause flag, query length  
   - Returns a simple numeric vector used as model input

3. **Prepare tensors – `prepare_data()` (main.py line 50)**  
   - Applies `extract_features()` to every query in the CSV  
   - Builds `X` (feature matrix) and `y_acc` (accuracy scores) as PyTorch tensors  
   - These are used to train the regression model

4. **Define accuracy model – `AccuracyRegressor` (main.py line 57)**  
   - Small neural network: `Linear(8 → 32) + ReLU + Linear(32 → 1)`  
   - Input: 8 SQL features  
   - Output: predicted execution accuracy

5. **Train model – `train_accuracy_model()` (main.py line 70)**  
   - Trains `AccuracyRegressor` on `X` and `y_acc` using MSE loss + Adam optimizer  
   - After this step, the model can predict accuracy for new SQL queries

6. **Rule-based type detection – `detect_query_type()` (main.py line 37)**  
   - No ML here, just rules:  
     - `GROUP BY` / `HAVING` → **complex**  
     - `JOIN` → **join**  
     - Otherwise → **simple**

7. **End-to-end prediction – `predict_query()` (main.py line 85)**  
   - Input: a SQL string + trained accuracy model  
   - Uses `detect_query_type()` to get the type  
   - Uses `extract_features()` + `acc_model` to predict accuracy  
   - Applies the rule:  
     - accuracy > 85 → **ALLOW EXECUTION**  
     - else → **BLOCK EXECUTION**  
   - Prints type, accuracy, and decision

8. **Main entrypoint – `main()` (main.py line 116)**  
   - Calls all the steps in order:  
     - `load_dataset()`  
     - `prepare_data()`  
     - `train_accuracy_model()`  
     - `predict_query()` on a sample JOIN query  

---

## 3. Sample Output

Below is an actual run of the system:

![Program Output](./out.png)

This example shows:
- The system correctly identifies the query as a **join**
- Predicts an execution accuracy of **68.03**
- Blocks execution because accuracy ≤ 85
