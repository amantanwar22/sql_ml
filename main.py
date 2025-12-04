import torch
import torch.nn as nn
import torch.optim as optim
import pandas as pd


def load_dataset():
    df = pd.read_csv("sql_dataset.csv")
    return df


def extract_features(sql):
    sql_lower = sql.lower()

    has_join = 1 if " join " in sql_lower else 0
    has_group_by = 1 if " group by " in sql_lower else 0
    has_order_by = 1 if " order by " in sql_lower else 0
    has_where = 1 if " where " in sql_lower else 0
    join_count = sql_lower.count(" join ")
    from_count = sql_lower.count(" from ")

    has_on_clause = 1 if " on " in sql_lower else 0
    query_length = len(sql_lower)

    return [
        has_join,
        has_group_by,
        has_order_by,
        has_where,
        join_count,
        from_count,
        has_on_clause,
        query_length
    ]


def detect_query_type(sql):
    sql_lower = sql.lower()

    # Complex queries
    if " group by " in sql_lower or " having " in sql_lower or ("select" in sql_lower and "(" in sql_lower):
        return "complex"
    # Join queries
    if " join " in sql_lower:
        return "join"
    # Simple queries
    return "simple"


def prepare_data(df):
    X_list = [extract_features(sql) for sql in df["sql"]]
    X = torch.tensor(X_list, dtype=torch.float32)

    y_acc = torch.tensor(df["accuracy"].values, dtype=torch.float32).unsqueeze(1)
    return X, y_acc

class AccuracyRegressor(nn.Module):
    def __init__(self):
        super().__init__()
        self.model = nn.Sequential(
            nn.Linear(8, 32),
            nn.ReLU(),
            nn.Linear(32, 1)
        )

    def forward(self, x):
        return self.model(x)


def train_accuracy_model(X, y_acc):
    model = AccuracyRegressor()
    optimizer = optim.Adam(model.parameters(), lr=0.01)
    criterion = nn.MSELoss()

    for epoch in range(400):
        optimizer.zero_grad()
        preds = model(X)
        loss = criterion(preds, y_acc)
        loss.backward()
        optimizer.step()

    return model


def predict_query(sql, acc_model):
    print("\nPredicting for SQL:")
    print(sql)

    # 1. Rule-based type detection
    predicted_type = detect_query_type(sql)

    # 2. Extract features for accuracy model
    feat = torch.tensor([extract_features(sql)], dtype=torch.float32)

    # 3. Predict accuracy
    predicted_accuracy = acc_model(feat).item()

    # 4. Execution decision
    decision = "ALLOW EXECUTION" if predicted_accuracy > 85 else "BLOCK EXECUTION"

    print("\nPREDICTION RESULTS")
    print("Predicted Type:", predicted_type)
    print("Predicted Accuracy:", round(predicted_accuracy, 2))
    print("Decision:", decision)

    return predicted_type, predicted_accuracy, decision


def main():
    df = load_dataset()
    X, y_acc = prepare_data(df)
    acc_model = train_accuracy_model(X, y_acc)
    test_sql = "SELECT * FROM orders o INNER JOIN customers c ON o.cid = c.id;"
    predict_query(test_sql, acc_model)

if __name__ == "__main__":
    main()

