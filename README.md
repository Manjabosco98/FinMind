# FinMind 💰

Sistema inteligente de análise e classificação de transações financeiras do Nubank utilizando IA.

## 📋 Descrição

O FinMind é uma solução automatizada para processar extratos bancários no formato OFX do Nubank, transformando dados brutos em informações organizadas e classificadas por categorias. O sistema utiliza inteligência artificial (OpenAI GPT-4o-mini) para classificar transações automaticamente, proporcionando insights financeiros valiosos.

## 🚀 Funcionalidades

- **Processamento de arquivos OFX**: Extração automática de dados de extratos bancários
- **Pipeline de dados estruturado**: Raw → Trusted → Business (ETL)
- **Classificação inteligente**: IA categoriza transações automaticamente
- **Múltiplas categorias**: Alimentação, Transporte, Moradia, Saúde, Educação, Lazer, etc.
- **Processamento em lote**: Processa múltiplos meses de dados simultaneamente
- **Regras de negócio**: Sistema híbrido com regras pré-definidas + IA
- **Relatórios em CSV**: Dados processados e classificados

## 🏗️ Arquitetura

```
FinMind/
├── src/
│   ├── Raw.py          # Extração de dados OFX para JSON
│   ├── trusted.py      # Transformação e limpeza dos dados
│   ├── business.py     # Classificação inteligente
│   ├── files/          # Arquivos de entrada (.ofx e .csv)
│   ├── reports/        # Arquivos de saída processados
│   └── utils/
│       └── helpers.py  # Classificador IA e regras de negócio
├── requirements.txt    # Dependências do projeto
└── README.md
```

### Pipeline de Processamento

1. **Raw Layer** (`Raw.py`): Extrai dados dos arquivos .ofx e gera `raw.json`
2. **Trusted Layer** (`trusted.py`): Processa e limpa dados, gera `trusted.csv`
3. **Business Layer** (`business.py`): Aplica classificação IA, gera `classified.csv`

## 📦 Instalação

### Pré-requisitos

- Python 3.8+
- Chave API da OpenAI
- Arquivos de extrato do Nubank (.ofx)

### Configuração

1. Clone o repositório:
```bash
git clone https://github.com/Manjabosco98/FinMind.git
cd FinMind
```

2. Instale as dependências:
```bash
pip install -r requirements.txt
```

3. Configure a chave da API OpenAI:
```bash
# Crie um arquivo .env na raiz do projeto
echo "api_key_openai=sua_chave_api_aqui" > .env
```

4. Organize os arquivos OFX na estrutura:
```
src/files/YYYY/MM - Mês/
├── NU_*.ofx
└── NU_*.csv
```

## 🎯 Como Usar

### Execução Completa do Pipeline

```bash
# 1. Processar arquivos OFX (Raw → JSON)
python src/Raw.py

# 2. Transformar dados (JSON → Trusted CSV)
python src/trusted.py

# 3. Classificar transações com IA (Trusted → Business CSV)
python src/business.py
```

### Estrutura dos Dados de Saída

**raw.json**: Dados brutos extraídos dos arquivos OFX
- Informações da conta, transações, datas, valores, descrições

**trusted.csv**: Dados limpos e padronizados
- Adição de campo `origem` (CAR/CAP para crédito/débito)
- Cálculos de receita, despesa e lucro

**classified.csv**: Dados classificados pela IA
- Categorias: Alimentação, Transporte, Moradia, Saúde, etc.
- Subcategorias detalhadas
- Nível de confiança da classificação
- Explicação do racional de classificação

## 🤖 Sistema de Classificação

### Categorias Disponíveis

- **Alimentação**: Supermercados, restaurantes, delivery
- **Transporte**: Combustível, Uber, transporte público
- **Moradia**: Aluguel, condomínio, contas (água, luz, internet)
- **Saúde**: Consultas, medicamentos, planos de saúde
- **Educação**: Cursos, livros, material escolar
- **Lazer**: Entretenimento, viagens, esportes
- **Compras**: Roupas, eletrônicos, diversos
- **Serviços**: Profissionais, manutenção, seguros
- **Tarifas/Taxas**: Anuidades, IOF, juros bancários
- **Transferência**: PIX, TED, transferências
- **Renda/Crédito**: Salário, depósitos, reembolsos
- **Investimentos**: Aplicações, fundos, CDB
- **Impostos/Tributos**: Taxas governamentais
- **Outros**: Não classificadas nas demais

### Regras Inteligentes

O sistema combina:
- **Regras pré-definidas**: Mapeamento por código MCC, palavras-chave
- **IA (GPT-4o-mini)**: Classificação contextual inteligente
- **Processamento assíncrono**: Até 6 classificações simultâneas
- **Sistema de confiança**: Score de 0-1 para cada classificação

## 📊 Tecnologias Utilizadas

- **Python 3.8+**: Linguagem principal
- **Pandas**: Manipulação de dados
- **OpenAI GPT-4o-mini**: Classificação inteligente
- **LangChain**: Framework para IA
- **ofxparse**: Parser de arquivos OFX
- **Pydantic**: Validação de dados estruturados
- **asyncio**: Processamento assíncrono

## 📄 Dependências Principais

```
pandas==2.3.3
openai==2.6.1
langchain==1.0.2
langchain-openai==1.0.1
ofxparse==0.21
pydantic==2.12.3
python-dotenv==1.1.1
tqdm==4.67.1
```

## ⚙️ Configuração Avançada

### Ajustar Concorrência da API
```python
# Em src/utils/helpers.py
MAX_CONCURRENCY = 6  # Reduza se receber erro 429
```

### Personalizar Categorias
```python
# Em src/utils/helpers.py
CATEGORIES = [
    "Sua_Categoria_Personalizada",
    # ... outras categorias
]
```

## 🔒 Segurança

- **Dados locais**: Todo processamento é feito localmente
- **API OpenAI**: Apenas descrições de transações são enviadas (sem dados pessoais sensíveis)
- **Arquivos .env**: Chaves API não são commitadas no repositório

## 📈 Exemplo de Uso

```python
import pandas as pd
from src.utils.helpers import classificar

# Carregar dados trusted
df = pd.read_csv('./src/reports/trusted.csv')

# Classificar com IA
df_classificado = classificar(df)

# Análise por categoria
resumo = df_classificado.groupby('classificacao')['valor'].sum()
print(resumo)
```

## 🤝 Contribuição

Contribuições são bem-vindas! Por favor:

1. Faça um fork do projeto
2. Crie uma branch para sua feature (`git checkout -b feature/AmazingFeature`)
3. Commit suas mudanças (`git commit -m 'Add some AmazingFeature'`)
4. Push para a branch (`git push origin feature/AmazingFeature`)
5. Abra um Pull Request

## 📝 Licença

Este projeto está sob a licença MIT. Veja o arquivo `LICENSE` para mais detalhes.

## 📞 Suporte

Para dúvidas ou problemas:
- Abra uma issue no GitHub
- Verifique se a chave da API OpenAI está configurada corretamente
- Confirme que os arquivos OFX estão na estrutura de pastas esperada

---

**⚡ Desenvolvido para automatizar e inteligentizar sua gestão financeira pessoal**
