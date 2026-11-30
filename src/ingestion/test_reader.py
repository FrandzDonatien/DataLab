from src.ingestion.csv_reader import read_usage_csv

df = read_usage_csv("data/raw/aaa_usage.csv")

print(df)
print("\nTotal records:", len(df))
print("Total volume:", df["volume_mb"].sum())