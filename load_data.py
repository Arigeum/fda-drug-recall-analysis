import json
import sqlite3
import pandas as pd

with open("data/drug-enforcement-0001-of-0001.json", "r", encoding="utf-8") as f:
    raw_data = json.load(f)

df = pd.json_normalize(raw_data["results"])

cols_to_keep = [
    "recall_number", "classification", "status", "recalling_firm",
    "state", "country", "voluntary_mandated", "report_date",
    "recall_initiation_date", "reason_for_recall", "product_description",
    "openfda.generic_name", "openfda.brand_name", "openfda.product_ndc"
]
df_subset = df[[c for c in cols_to_keep if c in df.columns]].copy()

for col in df_subset.columns:
    df_subset[col] = df_subset[col].apply(lambda x: ", ".join(x) if isinstance(x, list) else x)

df_subset.columns = [c.replace("openfda.", "") for c in df_subset.columns]

conn = sqlite3.connect("data/fda_recalls.db")
df_subset.to_sql("raw_recalls", conn, if_exists="replace", index=False)
conn.close()
print("Success! Loaded", len(df_subset), "records into data/fda_recalls.db")
