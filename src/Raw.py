import json
import locale
import ofxparse
from pathlib import Path
from datetime import datetime

locale.setlocale(locale.LC_TIME, 'pt_BR.UTF-8') # Define o idioma para português do Brasil

year = datetime.now().year
month = datetime.now().strftime('%B').capitalize()

path = Path(f'./src/files/{year}')
meses = [p.name for p in path.iterdir() if p.is_dir()]

if path.exists():
    jsons = []
    for mes in meses:
        path_mes = path / mes
        arquivos = path_mes.iterdir()
        for arquivo in arquivos:
            if arquivo.suffix == '.ofx':
                with open(arquivo, 'r', encoding="latin-1") as f: 
                    ofx = ofxparse.OfxParser.parse(f)
                account = ofx.account
                statement = ofx.account.statement
                transactions = statement.transactions
                for transaction in transactions:
                    registro = {
                        "cod_banco": account.routing_number,
                        "banco": account.institution.organization,
                        "agencia": ofx.account.branch_id,
                        "num_conta": account.account_id,
                        "tipo_conta": ofx.account.account_type,
                        "data_inicio": statement.start_date.strftime('%d/%m/%Y'),
                        "data_fim": statement.end_date.strftime('%d/%m/%Y'),
                        "saldo": float(statement.balance),
                        "favorecido": transaction.payee, # favorecido ou “quem recebeu/pagou”
                        "tipo_transacao": transaction.type, # tipo da transação (por exemplo, “debit”, “credit”, etc.)
                        "data": transaction.date.strftime('%d/%m/%Y'), # data da transação
                        "valor": float(transaction.amount), # valor da transação
                        "descricao": transaction.memo,
                        "cod_sic": transaction.sic, # código SIC (Standard Industrial Classification)
                        "cod_mcc": transaction.mcc, # código MCC (Merchant Category Code)
                    }
                    jsons.append(registro)
    # Criar o arquivo JSON
    with open('./src/reports/raw.json', 'w', encoding='utf-8') as arquivo:
        json.dump(jsons, arquivo, ensure_ascii=False, indent=4)