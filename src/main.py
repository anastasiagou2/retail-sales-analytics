# Retail Sales Analytics Project

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import streamlit as st
import sqlite3

print("Welcome to Retail Sales Analytics!")

# Load the dataset
df = pd.read_excel("data/Online Retail.xlsx")

# Display the first 5 rows
print(df.head())

# Display dataset dimensions
print("\nDataset dimensions:")
print(df.shape)

# Display column names
print("\nDataset columns:")
print(df.columns.tolist())

# Display data types
print("\nData types:")
print(df.dtypes)

# Check for missing values
print("\nMissing values:")
print(df.isnull().sum())

# Check for duplicate rows
print("\nDuplicate rows:")
print(df.duplicated().sum())

# Display descriptive statistics
print("\nDescriptive statistics:")
print(df.describe())

# ==========================
# DATA CLEANING
# ==========================

# Create a copy of the original dataset
df_clean = df.copy()

print("\nData cleaning started.")
print("Original dataset shape:", df.shape)
print("Copied dataset shape:", df_clean.shape)

# Remove duplicate rows
rows_before = len(df_clean)

df_clean = df_clean.drop_duplicates()

rows_after = len(df_clean)

print("\nDuplicate removal:")
print("Rows before:", rows_before)
print("Rows after:", rows_after)
print("Duplicates removed:", rows_before - rows_after)

# Check missing values after duplicate removal
print("\nMissing values after duplicate removal:")
print(df_clean.isnull().sum())

# Calculate missing values percentages
print("\nMissing values percentages:")
print((df_clean.isnull().mean() * 100).round(2))

# Handle missing product descriptions
df_clean["Description"] = df_clean["Description"].fillna("Unknown Product")

print("\nMissing descriptions after cleaning:")
print(df_clean["Description"].isnull().sum())

# Handle missing customer IDs
df_clean["HasCustomerID"] = df_clean["CustomerID"].notnull()

print("\nCustomer ID availability:")
print(df_clean["HasCustomerID"].value_counts())

# Identify cancelled transactions
df_clean["IsCancelled"] = df_clean["InvoiceNo"].astype(str).str.startswith("C")

print("\nCancelled transactions:")
print(df_clean["IsCancelled"].value_counts())

# Check invalid or unusual quantities
print("\nQuantity validation:")

print("Negative quantities:", (df_clean["Quantity"] < 0).sum())
print("Zero quantities:", (df_clean["Quantity"] == 0).sum())
print("Positive quantities:", (df_clean["Quantity"] > 0).sum())

# Compare negative quantities with cancellations
print("\nQuantity and cancellation analysis:")

print(pd.crosstab(
    df_clean["IsCancelled"],
    df_clean["Quantity"] < 0
))

# Check invalid or unusual unit prices
print("\nUnit price validation:")

print("Negative prices:", (df_clean["UnitPrice"] < 0).sum())
print("Zero prices:", (df_clean["UnitPrice"] == 0).sum())
print("Positive prices:", (df_clean["UnitPrice"] > 0).sum())

# Investigate negative unit prices
print("\nNegative price records:")
print(df_clean[df_clean["UnitPrice"] < 0].to_string(index=False))

# Investigate zero unit prices
print("\nZero price records (first 10):")
print(df_clean[df_clean["UnitPrice"] == 0].head(10).to_string(index=False))

# Investigate extreme quantities
print("\nTop 10 highest quantities:")
print(df_clean.nlargest(10, "Quantity").to_string(index=False))

# Investigate extreme unit prices
print("\nTop 10 highest unit prices:")
print(df_clean.nlargest(10, "UnitPrice").to_string(index=False))

# ==============================
# FEATURE ENGINEERING
# ==============================

# Calculate total transaction line amount
df_clean["TotalAmount"] = (
    df_clean["Quantity"] * df_clean["UnitPrice"]
)

print("\nTotal amount calculation:")
print(df_clean[["Quantity", "UnitPrice", "TotalAmount"]].head(10))

# Extract date and time features
df_clean["Year"] = df_clean["InvoiceDate"].dt.year
df_clean["Month"] = df_clean["InvoiceDate"].dt.month
df_clean["YearMonth"] = df_clean["InvoiceDate"].dt.strftime("%Y-%m")
df_clean["DayOfWeek"] = df_clean["InvoiceDate"].dt.day_name()
df_clean["Hour"] = df_clean["InvoiceDate"].dt.hour

print("\nDate and time features:")
print(df_clean[[
    "InvoiceDate",
    "Year",
    "Month",
    "YearMonth",
    "DayOfWeek",
    "Hour"
]].head(10))

# Define known non-product stock codes
non_product_codes = ["B", "M", "AMAZONFEE"]

# Identify valid sales using business rules
df_clean["IsValidSale"] = (
    (df_clean["Quantity"] > 0) &
    (df_clean["UnitPrice"] > 0) &
    (~df_clean["IsCancelled"]) &
    (~df_clean["StockCode"].isin(non_product_codes))
)

print("\nValid sales classification:")
print(df_clean["IsValidSale"].value_counts())

# Investigate special stock codes
special_codes = df_clean[
    ~df_clean["StockCode"].astype(str).str.match(r"^\d")
]

print("\nSpecial stock codes:")
print(special_codes["StockCode"].value_counts())

print("\nSpecial stock code descriptions:")
print(special_codes[[
    "StockCode", "Description"
]].drop_duplicates().to_string(index=False))

# Refine non-product stock codes
non_product_codes = [
    "B", "M", "AMAZONFEE", "POST",
    "D", "C2", "DOT", "BANK CHARGES",
    "S", "CRUK"
]

# Normalize stock codes for validation
stock_codes = df_clean["StockCode"].astype(str).str.upper()

# Update valid sales classification
df_clean["IsValidSale"] = (
    (df_clean["Quantity"] > 0) &
    (df_clean["UnitPrice"] > 0) &
    (~df_clean["IsCancelled"]) &
    (~stock_codes.isin(non_product_codes)) &
    (~stock_codes.str.startswith("GIFT_"))
)

print("\nUpdated valid sales classification:")
print(df_clean["IsValidSale"].value_counts())

# ==============================
# FINAL DATA QUALITY VALIDATION
# ==============================

print("\nFinal dataset dimensions:")
print(df_clean.shape)

print("\nRemaining duplicate rows:")
print(df_clean.duplicated().sum())

print("\nRemaining missing values:")
print(df_clean.isnull().sum())

print("\nFinal data types:")
print(df_clean.dtypes)

# Validate business rules
valid_sales = df_clean[df_clean["IsValidSale"]].copy()

assert (valid_sales["Quantity"] > 0).all(), "Invalid quantities found"

assert (valid_sales["UnitPrice"] > 0).all(), "Invalid prices found"

assert (~valid_sales["IsCancelled"]).all(), "Cancelled sales found"

valid_stock_codes = valid_sales["StockCode"].astype(str).str.upper()

assert (~valid_stock_codes.isin(non_product_codes)).all(), "Non-product codes found"

assert (~valid_stock_codes.str.startswith("GIFT_")).all(), "Gift vouchers found"

assert len(valid_sales) > 0, "No valid sales found"

print("\nAll business rule validation checks passed!")

# ==============================
# EXPORT CLEANED DATASETS
# ==============================

df_clean.to_csv("data/cleaned_retail.csv", index=False)

valid_sales.to_csv("data/valid_sales.csv", index=False)

print("\nDatasets exported successfully!")
print("Cleaned dataset rows:", len(df_clean))
print("Valid sales rows:", len(valid_sales))