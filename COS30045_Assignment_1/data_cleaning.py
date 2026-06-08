import pandas as pd
import numpy as np


# Load the dataset
file_path = 'oecd_patent_data.csv'  
df = pd.read_csv(file_path)


#Retrieve necessary columns only into dataframe and rename it
df = df[['Patent authorities','Measure','Reference area','TIME_PERIOD','OBS_VALUE']]

# Rename columns for clarity purposes
df.rename(columns={
    'Patent authorities': 'Authorities',
    'MEASURE': 'Measure',
    'Reference area' : 'Country',
    'TIME_PERIOD': 'Year',
    'OBS_VALUE': 'Score',
    }, inplace=True)

# trim whitespace from dataset
df['Authorities'] = df['Authorities'].str.strip() 
df['Measure'] = df['Measure'].str.strip() 
df['Country'] = df['Country'].str.strip() # remove white space 

#set datatype of number as integer
df['Year'] = df['Year'].astype(int)
df['Score'] = df['Score'].astype(int)

# Handle missing values by dropping that row if found any 
df.dropna()

# Check for duplicates rows
print("Number of duplicates:", df.duplicated().sum())

# Drop duplicates row if found any
df.drop_duplicates(inplace=True)

# Verify that we are already removed duplicates row
print("Number of duplicates after cleaning:", df.duplicated().sum())

# Save the cleaned and aggregated data
df.to_csv('cleaned_oecd_patent_data.csv', index=False)

print("Cleaned data saved to 'cleaned_oecd_patent_data.csv'")