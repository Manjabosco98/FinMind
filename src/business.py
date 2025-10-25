import pandas as pd
from pathlib import Path
from utils.helpers import classificar

path = Path(f'./src/reports/trusted.csv')
if path.exists():
    df = pd.read_csv(path, encoding='utf-8')
    df_classificado = classificar(df)
    df_classificado.to_csv('./src/reports/classified.csv', index=False, encoding='utf-8')