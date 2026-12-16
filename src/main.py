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