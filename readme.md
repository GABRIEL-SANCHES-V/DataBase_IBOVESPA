# 📊 Base Financeira Integrada LSTM  
Base de dados financeira estruturada para modelos preditivos com redes neurais LSTM.

## 📌 Visão Geral
A **Base Financeira Integrada LSTM** reúne, padroniza e enriquece dados contábeis, financeiros e setoriais de empresas brasileiras com **liquidez média diária superior a R$ 500.000**.  
Criada a partir da integração das plataformas **Fundamentus** e **StatusInvest**, a base está preparada para aplicações em modelagem preditiva, principalmente com **LSTM**, e análises fundamentalistas.

---

## 📁 Estrutura da Base
- **Versão:** 1.0  
- **Formato:** CSV e JSON  
- **Empresas:** 195 (pode variar conforme dados das fontes)  
- **Período:** 2010 a 2025  
- **Atualização:** anual (expansão semestral/trimestral opcional)

### **Arquivos produzidos**
- **CSVs** → um arquivo por empresa, contendo séries históricas trimestrais.  
- **JSON final** → metadados como *ticker, subsetor e segmento*.

---

## 🔍 Fontes de Dados
- **Fundamentus** → planilhas brutas de demonstrativos financeiros.  
- **StatusInvest** → metadados empresariais (setor, subsetor, segmento) e validação de tickers.

---

# 🏗️ Pipeline de Construção da Base

## **Etapa 1 — Consolidação e Validação da Lista de Empresas**
- Coleta de tickers em StatusInvest e Fundamentus  
- Comparação e sincronização entre fontes  
- Padronização de nomes  
- Validação da existência dos arquivos locais  

---

## **Etapa 2 — Coleta de Metadados Setoriais**
- Navegação automatizada via Selenium  
- Extração de setor, subsetor e segmento para cada ticker  
- Armazenamento consolidado em `final_companies.json`  

---

## **Etapa 3 — Normalização das Planilhas de Dados Brutos**
- Padronização da estrutura de planilhas do Fundamentus  
- Ajustes para empresas financeiras e não financeiras  
- Salvamento em diretório normalizado  

---

## **Etapa 4 — Construção dos CSVs com Indicadores Fundamentais**
- Reinicialização da pasta de CSVs  
- Extração automatizada dos indicadores financeiros principais  
- Indicadores como:  
  - Ativo Total  
  - Patrimônio Líquido  
  - Receita Líquida  
  - Lucro Líquido  
  - EBIT  
  - CFO  

---

## **Etapa 5 — Cálculo de Indicadores Financeiros Derivados**
Para cada empresa:  
- Leitura do CSV  
- Cálculo do indicador  
- Escrita como nova coluna  

Indicadores derivados incluem:  
- ROA  
- ROIC  
- Margem Bruta  
- Liquidez Corrente  
- Giro de Ativos  
- Earnings Yield  
- EV  
- Alavancagem Financeira  

---

# 📑 Indicadores Disponíveis
Lista completa dos indicadores presentes nos arquivos CSV e JSON:

| Indicador | Periodicidade | Fonte | Local |
|----------|---------------|--------|--------|
| Ticker | – | StatusInvest | JSON |
| Subsetor | – | StatusInvest | JSON |
| Segmento | – | StatusInvest | JSON |
| Ativo Total | Trimestral | Fundamentus | CSV |
| Ativo Circulante | Trimestral | Fundamentus | CSV |
| Passivo Circulante | Trimestral | Fundamentus | CSV |
| Capital Social | Trimestral | Fundamentus | CSV |
| Patrimônio Líquido | Trimestral | Fundamentus | CSV |
| Receita Líquida | Trimestral | Fundamentus | CSV |
| Custo de Produtos Vendidos | Trimestral | Fundamentus | CSV |
| Lucro Líquido | Trimestral | Fundamentus | CSV |
| EBIT | Trimestral | Fundamentus | CSV |
| Capital Investido | Trimestral | Fundamentus | CSV |
| Dívida de Longo Prazo | Trimestral | Fundamentus | CSV |
| CFO | Trimestral | Fundamentus | CSV |
| ROA, ROIC, Margens, EV, etc. | Trimestral | Calculado | CSV |
| Amortização/Depreciação | Trimestral | DFP CVM | CSV |

---

# ⚙️ Como Gerar a Base

## **1. Baixe o repositório**
Mantenha a seguinte estrutura:

