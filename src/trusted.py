import pandas as pd
from pathlib import Path

path = Path(f'./src/reports/raw.json')
if path.exists():
    df = pd.read_json(path, encoding='utf-8')
    df["origem"] = df['tipo_transacao'].map({'credit': 'CAR', 'debit': 'CAP'})
    receita = df.loc[df['tipo_transacao'] == 'credit', 'valor'].sum()
    despesa = df.loc[df['tipo_transacao'] == 'debit', 'valor'].sum() * -1
    lucro = receita - despesa

    df.to_csv('./src/reports/trusted.csv', index=False, encoding='utf-8')