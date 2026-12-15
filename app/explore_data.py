import pandas as pd
import os 

#Project data folder
data_path = "data/raw"

print("CivicPulse Project Started")
print("Data folder:", data_path)
# Check CSV files
files = os.listdir(data_path)

print("Files in raw folder:", files)
# Load CSV data 
file_path = os.path.join(data_path, files[0])

df = pd.read_csv(file_path)

print("Data loaded successfully!")
print("Row and Columns:", df.shape)

print("\nFirst 5 Rows:")
print(df.head())
# Dataset Information
print("\nDataset Information:")
print(df.info())

# Missing Values
print("\nMissing Values:")
print(df.isnull().sum())

# Statistical Summary
print("\nStatistical Summary:")
print(df.describe())
# Check Column Names
print("\nColumn Names:")
print(df.columns.tolist())

# Check Data Types
print("\nData Types:")
print(df.dtypes)
# Check Duplicate Records
print("\nDublicate Rows:")
print(df.duplicated().sum())

# Check Missing Values Percentage
print("\nMissing Values Percentage:")
print(df.isnull().mean() * 100)
# Remove Duplicate Rows
df_cleaned = df.drop_duplicates()

print("\nData After Removing Duplicates:")
print("Original Rows:", len(df))
print("Cleaned Rows:", len(df_cleaned))
print("Duplicates Removed:", len(df) - len(df_cleaned))
# Handle Missing Values

df_cleaned["AREA"] = df_cleaned["AREA"].fillna("Unknown")

df_cleaned["CUST_ID"] = df_cleaned["CUST_ID"].fillna("Unknown")

df_cleaned["PLAN"] = df_cleaned["PLAN"].fillna("Unknown")

print("\nMissing Values After Cleaning:")
print(df_cleaned.isnull().sum())
# Save Cleaned Data

output_path = "data/cleaned/cleaned_tickets.csv"

os.makedirs("data/cleaned", exist_ok=True)

df_cleaned.to_csv(output_path, index=False)

print("\nCleaned Data Saved Successfully!")
print("File Location:", output_path)
# Exploratory Data Analysis (EDA)

# Load cleaned data
df = pd.read_csv("data/cleaned/cleaned_tickets.csv")

# Total number of tickets
print("\nTotal Tickets:", len(df))

# Complaints by Area
print("\nTickets by Area:")
print(df["AREA"].value_counts())

# Complaints by State
print("\nTickets by State:")
print(df["STATE"].value_counts())

# Most common issues
print("\nMost Common Issues:")
print(df["ISSUE"].value_counts())
import matplotlib.pyplot as plt

# Most common issues chart
issue_counts = df_cleaned["ISSUE"].value_counts().head(5)

plt.figure(figsize=(10, 5))
issue_counts.plot(kind="bar")

plt.title("Top 5 Common Issues")
plt.xlabel("Issues")
plt.ylabel("Number of Tickets")
plt.xticks(rotation=45)
plt.tight_layout()
plt.show()

# Standardize ticket status
df_cleaned["STATE"] = df_cleaned["STATE"].str.strip().str.upper()
state_counts = df["STATE"].value_counts()

# Tickets by State Graph
state_counts = df_cleaned["STATE"].value_counts()

plt.figure(figsize=(10, 6))
state_counts.plot(kind="bar")

plt.title("Tickets by Status")
plt.xlabel("State")
plt.ylabel("Number of Tickets")
plt.xticks(rotation=45)
plt.tight_layout()
df_cleaned.to_csv(output_path, index=False)

print("Updated cleaned data saved successfully!")