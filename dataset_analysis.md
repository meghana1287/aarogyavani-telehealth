## File: media_1790488463511.csv
- **Number of rows:** 10576
- **Number of columns:** 6
- **Column names:** ['Patient_ID', 'Age', 'Gender', 'Symptoms', 'Symptom_Count', 'Disease']
- **Disease/condition column:** Disease
- **Symptom columns:** ['Symptoms']
- **Missing values:**\n`\nPatient_ID       0
Age              0
Gender           0
Symptoms         0
Symptom_Count    0
Disease          0\n`
- **Duplicate rows:** 0
- **Unique diseases:** 30
- **Unique symptoms:** 28
- **Data types:**\n`\nPatient_ID        int64
Age               int64
Gender           object
Symptoms         object
Symptom_Count     int64
Disease          object\n`
- **Symptom type:** text

## File: media_1790488469157.csv
- **Number of rows:** 10576
- **Number of columns:** 6
- **Column names:** ['Patient_ID', 'Age', 'Gender', 'Symptoms', 'Symptom_Count', 'Disease']
- **Disease/condition column:** Disease
- **Symptom columns:** ['Symptoms']
- **Missing values:**\n`\nPatient_ID       0
Age              0
Gender           0
Symptoms         0
Symptom_Count    0
Disease          0\n`
- **Duplicate rows:** 0
- **Unique diseases:** 30
- **Unique symptoms:** 28
- **Data types:**\n`\nPatient_ID        int64
Age               int64
Gender           object
Symptoms         object
Symptom_Count     int64
Disease          object\n`
- **Symptom type:** text

## File: media_1790488473993.csv
- **Number of rows:** 3848
- **Number of columns:** 6
- **Column names:** ['Patient_ID', 'Age', 'Gender', 'Symptoms', 'Symptom_Count', 'Disease']
- **Disease/condition column:** Disease
- **Symptom columns:** ['Symptoms']
- **Missing values:**\n`\nPatient_ID       0
Age              0
Gender           0
Symptoms         0
Symptom_Count    0
Disease          0\n`
- **Duplicate rows:** 0
- **Unique diseases:** 30
- **Unique symptoms:** 28
- **Data types:**\n`\nPatient_ID        int64
Age               int64
Gender           object
Symptoms         object
Symptom_Count     int64
Disease          object\n`
- **Symptom type:** text

## File: media_1790488478935.csv
- **Number of rows:** 349
- **Number of columns:** 10
- **Column names:** ['Disease', 'Fever', 'Cough', 'Fatigue', 'Difficulty Breathing', 'Age', 'Gender', 'Blood Pressure', 'Cholesterol Level', 'Outcome Variable']
- **Disease/condition column:** Disease
- **Symptom columns:** ['Fever', 'Cough', 'Fatigue', 'Difficulty Breathing']
- **Missing values:**\n`\nDisease                 0
Fever                   0
Cough                   0
Fatigue                 0
Difficulty Breathing    0
Age                     0
Gender                  0
Blood Pressure          0
Cholesterol Level       0
Outcome Variable        0\n`
- **Duplicate rows:** 49
- **Unique diseases:** 116
- **Unique symptoms:** 4
- **Data types:**\n`\nDisease                 object
Fever                   object
Cough                   object
Fatigue                 object
Difficulty Breathing    object
Age                      int64
Gender                  object
Blood Pressure          object
Cholesterol Level       object
Outcome Variable        object\n`
- **Symptom type:** binary/categorical

## Analysis of multiple CSV files
Files 1, 2, and 3 share the same schema (Patient_ID, Age, Gender, Symptoms, Symptom_Count, Disease) and represent parts of the same dataset. File 4 uses a different schema with one-hot encoded symptoms/features and an Outcome Variable.