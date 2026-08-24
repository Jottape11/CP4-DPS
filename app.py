"""Aplicacao Streamlit do Checkpoint 4 de DPS.

Integrantes do grupo:
    Joao Pedro Maschion da Cruz Sa .......... RM 570509
    Gustavo Rezende Louro ................... RM 570708
    Joao Pedro Lagonegro Bosco e Silva ...... RM 569444
    Raul Azzi Corsi ......................... RM 569022
    Lucas Henrique Alves da Silva ........... RM 572216

Usa o mesmo modelo do notebook checkpoint.ipynb:

    T(r) = K / (C - r), com C = 50 req/s e K = 1000 ms*req/s

Execucao local:
    streamlit run app.py
"""

import matplotlib.pyplot as plt
import numpy as np
import streamlit as st

CAPACIDADE_MAXIMA = 50.0      # C, capacidade teorica da infraestrutura [req/s]
CONSTANTE_MODELO = 1000.0     # K, constante de escala do modelo [ms*req/s]
SLA_MS = 200.0                # referencia de desempenho [ms]
CARGA_SEGURA_MAXIMA = 45.0    # maior carga que respeita o SLA [req/s]
CARGA_ATENCAO = 40.0          # inicio da zona de atencao [req/s]

DADOS_TESTE_CARGA = {
    "carga": [10, 20, 30, 35, 40, 45, 48],
    "tempo": [25, 33, 50, 67, 100, 200, 500],
}


def tempo_resposta(carga):
    """Tempo medio de resposta previsto, em milissegundos.

    Fora de [0, 50) o modelo perde significado fisico: a fila cresce
    indefinidamente e o resultado passa a ser negativo.
    """
    carga = np.asarray(carga, dtype=float)
    if np.any(carga < 0) or np.any(carga >= CAPACIDADE_MAXIMA):
        raise ValueError(
            f"Carga fora do dominio operacional [0, {CAPACIDADE_MAXIMA}) req/s."
        )
    return CONSTANTE_MODELO / (CAPACIDADE_MAXIMA - carga)


def classificar_operacao(carga):
    if carga >= CARGA_SEGURA_MAXIMA:
        return "Regiao critica", "critico"
    if carga >= CARGA_ATENCAO:
        return "Zona de atencao", "atencao"
    return "Operacao segura", "seguro"


st.set_page_config(page_title="Saturacao de API - Jovi", layout="wide")

st.title("Analise de saturacao da API")
st.caption(
    "Checkpoint 4 - Differentiated Problem Solving | FIAP | "
    "Limites aplicados ao desempenho de APIs"
)

st.markdown(
    """
A API da Jovi, empresa parceira do Challenge, responde rapido sob carga baixa, mas o
tempo medio de resposta cresce cada vez mais rapido conforme o numero de requisicoes
por segundo se aproxima da capacidade da infraestrutura, estimada em 50 requisicoes
por segundo.

Variaveis do modelo:

| Simbolo | Significado | Unidade |
|---|---|---|
| `r` | requisicoes recebidas por segundo (variavel independente) | req/s |
| `T(r)` | tempo medio de resposta da API (variavel dependente) | ms |
| `C = 50` | capacidade teorica de processamento | req/s |
| `K = 1000` | constante de escala ajustada aos dados do teste de carga | ms x req/s |

O modelo e o mesmo do notebook:
"""
)
st.latex(r"T(r) = \frac{K}{C - r} = \frac{1000}{50 - r} \qquad 0 \le r < 50")

st.divider()

coluna_controle, coluna_resultado = st.columns([1, 1])

with coluna_controle:
    st.subheader("1. Escolha a carga")
    carga_escolhida = st.slider(
        "Requisicoes por segundo (r)",
        min_value=0.0,
        max_value=49.9,
        value=35.0,
        step=0.1,
        help="O limite superior e 49,9 req/s porque r = 50 esta fora do dominio: "
             "e a assintota vertical do modelo.",
    )
    sla_escolhido = st.number_input(
        "SLA de latencia de referencia (ms)",
        min_value=50.0,
        max_value=2000.0,
        value=SLA_MS,
        step=10.0,
        help="Tempo maximo de resposta considerado aceitavel pela operacao.",
    )

# De K/(C-r) <= SLA vem r <= C - K/SLA
carga_maxima_sla = CAPACIDADE_MAXIMA - CONSTANTE_MODELO / sla_escolhido

with coluna_resultado:
    st.subheader("2. Resultado previsto")
    try:
        tempo_previsto = float(tempo_resposta(carga_escolhida))
    except ValueError as erro:
        st.error(f"Entrada invalida: {erro}")
        st.stop()

    utilizacao = carga_escolhida / CAPACIDADE_MAXIMA
    metrica_a, metrica_b, metrica_c = st.columns(3)
    metrica_a.metric("Tempo de resposta", f"{tempo_previsto:.1f} ms",
                     delta=f"{tempo_previsto - sla_escolhido:+.1f} ms vs SLA",
                     delta_color="inverse")
    metrica_b.metric("Utilizacao da capacidade", f"{utilizacao:.1%}")
    metrica_c.metric("Folga ate a saturacao",
                     f"{CAPACIDADE_MAXIMA - carga_escolhida:.1f} req/s")

    rotulo, nivel = classificar_operacao(carga_escolhida)
    if tempo_previsto > sla_escolhido:
        st.error(
            f"{rotulo}: o tempo previsto ({tempo_previsto:.1f} ms) viola o SLA de "
            f"{sla_escolhido:.0f} ms. Carga maxima admissivel para esse SLA: "
            f"{carga_maxima_sla:.1f} req/s."
        )
    elif nivel == "atencao":
        st.warning(
            f"{rotulo}: ainda dentro do SLA, mas a curva ja esta na regiao de "
            f"crescimento acelerado. Uma variacao pequena de carga produz uma variacao "
            f"grande de latencia."
        )
    else:
        st.success(
            f"{rotulo}: tempo previsto bem abaixo do SLA de {sla_escolhido:.0f} ms."
        )

    # Derivada T'(r) = K / (C - r)^2
    sensibilidade = CONSTANTE_MODELO / (CAPACIDADE_MAXIMA - carga_escolhida) ** 2
    st.info(
        f"Sensibilidade nesta carga: cada +1 req/s custa cerca de "
        f"+{sensibilidade:.1f} ms de latencia. Em 10 req/s esse custo e de 0,6 ms; "
        f"em 48 req/s chega a 250 ms."
    )

st.divider()

st.subheader("3. Comportamento da funcao")

eixo_r = np.linspace(0, 49.5, 600)
eixo_t = CONSTANTE_MODELO / (CAPACIDADE_MAXIMA - eixo_r)

figura, eixo = plt.subplots(figsize=(10, 5.5))
eixo.plot(eixo_r, eixo_t, linewidth=2.2, color="#1f4e79",
          label=r"Modelo $T(r) = 1000/(50-r)$")
eixo.scatter(DADOS_TESTE_CARGA["carga"], DADOS_TESTE_CARGA["tempo"],
             color="#c00000", zorder=5, s=55, label="Dados do teste de carga")

eixo.axvline(CAPACIDADE_MAXIMA, color="black", linestyle="--", linewidth=1.6,
             label="Assintota vertical: r = 50 req/s")
eixo.axhline(sla_escolhido, color="#2e7d32", linestyle=":", linewidth=1.8,
             label=f"SLA de latencia = {sla_escolhido:.0f} ms")
eixo.axvspan(carga_maxima_sla, CAPACIDADE_MAXIMA, color="red", alpha=0.12,
             label=f"Regiao critica (r > {carga_maxima_sla:.1f} req/s)")

eixo.scatter([carga_escolhida], [tempo_previsto], color="#ff8f00", s=180, zorder=6,
             edgecolor="black", linewidth=1.2, marker="D",
             label=f"Carga selecionada: {carga_escolhida:.1f} req/s")
eixo.annotate(
    f"{tempo_previsto:.1f} ms",
    xy=(carga_escolhida, tempo_previsto),
    xytext=(carga_escolhida - 12, tempo_previsto + 130),
    fontsize=11, fontweight="bold",
    arrowprops=dict(arrowstyle="->", color="#ff8f00", linewidth=1.6),
)

eixo.set_title("Tempo medio de resposta da API em funcao da carga de requisicoes",
               fontsize=13, fontweight="bold")
eixo.set_xlabel("Carga r  [requisicoes por segundo]", fontsize=11)
eixo.set_ylabel("Tempo medio de resposta T(r)  [milissegundos]", fontsize=11)
eixo.set_xlim(0, 53)
eixo.set_ylim(0, max(900, tempo_previsto * 1.35))
eixo.grid(alpha=0.3)
eixo.legend(loc="upper left", fontsize=9)

st.pyplot(figura)

st.caption(
    "A curva nao cruza a reta r = 50: ela cresce sem limite ao se aproximar dela. "
    "Esse crescimento e o que o limite lateral lim(r->50-) T(r) = +infinito descreve."
)

st.divider()

st.subheader("4. O que isso significa para a operacao")

coluna_esquerda, coluna_direita = st.columns(2)

with coluna_esquerda:
    st.markdown(
        f"""
**Capacidade teorica x capacidade operacional segura**

- Capacidade teorica da infraestrutura: {CAPACIDADE_MAXIMA:.0f} req/s
- Capacidade operacional segura (SLA de {sla_escolhido:.0f} ms):
  {carga_maxima_sla:.1f} req/s ({carga_maxima_sla / CAPACIDADE_MAXIMA:.0%} da teorica)

A capacidade teorica nao e um alvo de operacao, e o valor que o sistema nunca
alcanca. Em r = 50 o modelo nao produz um numero grande, produz uma divisao por
zero.
"""
    )

with coluna_direita:
    st.markdown(
        """
**Como usar esta tela**

1. Arraste o slider ate a carga de pico observada em producao.
2. Compare o tempo previsto com o SLA.
3. Se o alerta ficar vermelho, a carga precisa ser reduzida (rate limiting,
   cache) ou a capacidade aumentada (escala horizontal), o que desloca a
   assintota para a direita.
"""
    )

with st.expander("Fundamentacao matematica (limites)"):
    st.markdown(
        """
O modelo tem a forma do tempo de resposta de um sistema com fila M/M/1, em que o
tempo de resposta e o inverso da capacidade ociosa.

Limite lateral a esquerda, resultado infinito:
"""
    )
    st.latex(r"\lim_{r \to 50^-} \frac{1000}{50 - r} = +\infty")
    st.markdown(
        "Conforme a carga se aproxima da capacidade, a fila de requisicoes cresce sem "
        "limite. Nao existe em r = 50 um valor de latencia ruim porem estavel: nao "
        "existe valor nenhum."
    )
    st.markdown("Limite lateral a direita, matematicamente valido e fisicamente impossivel:")
    st.latex(r"\lim_{r \to 50^+} \frac{1000}{50 - r} = -\infty")
    st.markdown(
        "Tempo de resposta negativo nao existe, e por isso o dominio operacional do "
        "modelo e 0 <= r < 50."
    )
    st.markdown("Limite na origem, resultado finito, que e a latencia de base:")
    st.latex(r"\lim_{r \to 0^+} \frac{1000}{50 - r} = 20\ \text{ms}")
    st.markdown(
        "Como os limites laterais em r = 50 sao diferentes, o limite nesse ponto nao "
        "existe e a funcao tem ali uma descontinuidade infinita."
    )

st.divider()
st.caption(
    "Aplicacao do Checkpoint 4 de Differentiated Problem Solving, FIAP 2026. "
    "O modelo e identico ao analisado em checkpoint.ipynb."
)
st.caption(
    "Grupo: Joao Pedro Maschion da Cruz Sa (RM 570509), Gustavo Rezende Louro "
    "(RM 570708), Joao Pedro Lagonegro Bosco e Silva (RM 569444), Raul Azzi Corsi "
    "(RM 569022), Lucas Henrique Alves da Silva (RM 572216)."
)
