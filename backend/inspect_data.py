import pandas as pd

df = pd.read_csv('app/ml/data/Training.csv')
print('All 41 diseases:')
for d in sorted(df['prognosis'].unique()):
    print(f'  {d}')

print()
# Check Symptom2Disease.csv
df2 = pd.read_csv('app/ml/data/Symptom2Disease.csv')
print('Symptom2Disease shape:', df2.shape)
print('Columns:', list(df2.columns))
print('Sample rows:')
print(df2.head(10).to_string())

# Check current aliases coverage
from app.services.ml_service import SYMPTOM_ALIASES, CANONICAL_SYMPTOMS
covered = set(SYMPTOM_ALIASES.keys())
all_syms = set(CANONICAL_SYMPTOMS)
uncovered = all_syms - covered
print(f'\nCanonical symptoms: {len(all_syms)}')
print(f'Covered by aliases: {len(covered)}')
print(f'NOT covered: {len(uncovered)}')
print('Uncovered symptoms:')
for s in sorted(uncovered):
    print(f'  {s}')
