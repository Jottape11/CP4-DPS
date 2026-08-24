# Checkpoint 4 - Limites, desempenho de APIs e Streamlit

**Differentiated Problem Solving** · Prof. Jones Egydio · FIAP 2026
**Empresa parceira do Challenge:** Jovi

## Integrantes do grupo

| Nome | RM |
|---|---|
| João Pedro Maschion da Cruz Sá | 570509 |
| Gustavo Rezende Louro | 570708 |
| João Pedro Lagonegro Bosco e Silva | 569444 |
| Raul Azzi Corsi | 569022 |
| Lucas Henrique Alves da Silva | 572216 |

Modelagem matemática do tempo de resposta de uma API em função da carga de requisições.
A região de saturação é identificada por meio de limites, com implementação em Python
(SymPy e Matplotlib) e uma aplicação em Streamlit para apoio à decisão técnica.

---

## O problema

O tempo médio de resposta da API cresce pouco sob carga baixa, mas cresce muito rápido
quando a carga se aproxima da capacidade da infraestrutura, estimada em 50 req/s. A
pergunta é até que carga o sistema pode operar com segurança.

## O resultado

$$T(r) = \frac{1000}{50 - r} \text{ ms}, \qquad 0 \le r < 50$$

| Resultado | Valor |
|---|---|
| Ajuste aos dados do teste de carga | erro máximo de 1,0% (R² = 0,9999 na linearização) |
| Limite em 50 req/s pela esquerda | $\lim_{r \to 50^-} T(r) = +\infty$, assíntota vertical |
| Limite bilateral em 50 req/s | não existe (descontinuidade infinita) |
| Latência de base, $T(0)$ | 20 ms |
| Capacidade teórica | 50 req/s, nunca atingível |
| Capacidade operacional segura (SLA 200 ms) | 45 req/s |
| Regime de operação recomendado | abaixo de 40 req/s |

Conclusão principal: 50 req/s não é o quanto o sistema aguenta, é onde ele deixa de ter
regime estável. Capacidade teórica e capacidade operacional segura são coisas diferentes.

---

## Arquivos

| Arquivo | Conteúdo |
|---|---|
| `checkpoint.ipynb` | Documento principal: relatório, modelo matemático, cálculo dos limites, código, gráficos, simulações e recomendações |
| `app.py` | Aplicação Streamlit (gerada pela seção 7 do notebook) |
| `requirements.txt` | Dependências |
| `README.md` | Este arquivo |

---

## Como executar

### 1. Instalar as dependências

```bash
pip install -r requirements.txt
```

No Windows, se o comando `pip` não for reconhecido, use `py -m pip install -r requirements.txt`.

### 2. Executar o notebook

```bash
jupyter notebook checkpoint.ipynb
```

No Jupyter, use Cell -> Run All para executar do início ao fim. O notebook é entregue com
todas as saídas e gráficos preservados.

No Windows: `py -m jupyter notebook checkpoint.ipynb`

A execução do notebook regrava o arquivo `app.py`, pela célula com `%%writefile app.py`
na seção 7. É isso que garante que a função usada na aplicação seja a mesma analisada no
notebook.

### 3. Iniciar a aplicação

```bash
streamlit run app.py
```

No Windows, se o comando `streamlit` não estiver no PATH: `py -m streamlit run app.py`

A aplicação abre em `http://localhost:8501`.

---

## O que a aplicação faz

- Slider de carga (0 a 49,9 req/s) e campo editável para o SLA de latência.
- Tempo de resposta previsto, utilização da capacidade e folga até a saturação.
- Alerta por faixa: verde para operação segura, amarelo para zona de atenção, vermelho
  para região crítica ou SLA violado.
- Sensibilidade local, ou seja, quantos milissegundos custa cada requisição por segundo
  adicional naquele ponto (de 0,6 ms em 10 req/s a 100 000 ms em 49,9 req/s).
- Gráfico com a curva do modelo, os dados do teste de carga, a assíntota vertical, a
  linha do SLA, a região crítica e a carga selecionada.
- Fundamentação matemática dos limites em um painel expansível.

---

## Estrutura da análise no notebook

1. Contexto do problema e dados do teste de carga
2. Variáveis, unidades, domínio matemático e domínio operacional
3. Construção do modelo, com justificativa pela teoria de filas (M/M/1) e ajuste por
   linearização de $1/T$
4. Análise de limites: quatro limites com classificação (finito, infinito ou inexistente)
   e interpretação operacional
5. Simulações numéricas e gráficos
6. Capacidade teórica x capacidade operacional segura
7. Geração e documentação da aplicação Streamlit
8. Interpretação e recomendações à infraestrutura
9. Limitações do modelo e dados adicionais necessários
10. Conclusão

---

## Ambiente testado

Python 3.14 · sympy 1.14 · numpy 2.4 · pandas 3.0 · matplotlib 3.10 · streamlit 1.61
