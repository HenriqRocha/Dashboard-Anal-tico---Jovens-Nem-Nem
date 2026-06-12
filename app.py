import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

st.set_page_config(
    page_title="Jovens Nem-Nem no Brasil · 2023",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Estilos ────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
    [data-testid="stAppViewContainer"] { background-color: #F4F6F9; }
    [data-testid="stSidebar"] > div:first-child {
        background-color: #1A2745;
        padding-top: 2rem;
    }
    [data-testid="stSidebar"] label,
    [data-testid="stSidebar"] .stMarkdown p,
    [data-testid="stSidebar"] span { color: #CBD5E0 !important; }
    [data-testid="stSidebar"] h2,
    [data-testid="stSidebar"] h3 { color: #FFFFFF !important; }

    .kpi-card {
        background: white;
        border-radius: 10px;
        padding: 18px 22px;
        border-top: 4px solid #E84855;
        box-shadow: 0 1px 6px rgba(0,0,0,0.07);
        display: flex;
        flex-direction: column;
        gap: 4px;
    }
    .kpi-label {
        font-size: 0.7rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.08em;
        color: #718096;
    }
    .kpi-value {
        font-size: 2rem;
        font-weight: 800;
        color: #1A2745;
        line-height: 1.1;
    }
    .section-title {
        font-size: 0.95rem;
        font-weight: 700;
        color: #1A2745;
        margin-bottom: 2px;
    }
    .section-sub {
        font-size: 0.74rem;
        color: #718096;
        margin-bottom: 12px;
    }
    .exec-card {
        background: white;
        border-radius: 10px;
        padding: 20px 24px;
        box-shadow: 0 1px 6px rgba(0,0,0,0.07);
        margin-bottom: 12px;
    }
    hr { border-color: #E2E8F0; margin: 1rem 0; }
</style>
""", unsafe_allow_html=True)

# ── Mapeamentos ────────────────────────────────────────────────────────────────
UF_MAP = {
    11: "RO", 12: "AC", 13: "AM", 14: "RR", 15: "PA", 16: "AP", 17: "TO",
    21: "MA", 22: "PI", 23: "CE", 24: "RN", 25: "PB", 26: "PE",
    27: "AL", 28: "SE", 29: "BA",
    31: "MG", 32: "ES", 33: "RJ", 35: "SP",
    41: "PR", 42: "SC", 43: "RS",
    50: "MS", 51: "MT", 52: "GO", 53: "DF",
}

REGIAO_MAP = {
    11: "Norte", 12: "Norte", 13: "Norte", 14: "Norte",
    15: "Norte", 16: "Norte", 17: "Norte",
    21: "Nordeste", 22: "Nordeste", 23: "Nordeste", 24: "Nordeste",
    25: "Nordeste", 26: "Nordeste", 27: "Nordeste", 28: "Nordeste", 29: "Nordeste",
    31: "Sudeste", 32: "Sudeste", 33: "Sudeste", 35: "Sudeste",
    41: "Sul", 42: "Sul", 43: "Sul",
    50: "Centro-Oeste", 51: "Centro-Oeste", 52: "Centro-Oeste", 53: "Centro-Oeste",
}

SEXO_MAP = {1: "Masculino", 2: "Feminino"}

RACA_MAP = {
    1: "Branca", 2: "Preta", 3: "Amarela", 4: "Parda", 5: "Indígena",
}

ESCOL_MAP = {
    1: "Sem instrução",
    2: "Fund. incomp. (1–4a)",
    3: "Fund. incomp. (5–8a)",
    4: "Fund. completo",
    5: "Médio completo",
    6: "Superior incomp.",
    7: "Superior completo+",
}
ESCOL_ORDER = list(ESCOL_MAP.values())

CORES_REGIAO = {
    "Norte":        "#2E86AB",
    "Nordeste":     "#E84855",
    "Sudeste":      "#3BB273",
    "Sul":          "#F7C948",
    "Centro-Oeste": "#9B5DE5",
}

CORES_RACA = {
    "Branca":   "#4A90D9",
    "Preta":    "#2D3748",
    "Parda":    "#E8A838",
    "Amarela":  "#F7C948",
    "Indígena": "#3BB273",
}

SM_2023 = 1320

# ── Carga de dados ─────────────────────────────────────────────────────────────
@st.cache_data
def carregar_dados():
    df = pd.read_csv("dados_jovens_para_analise.csv")
    for col in ["Sexo", "Raca", "Escolaridade", "Frequenta_Escola", "Situacao_Forca_Trabalho"]:
        df[col] = pd.to_numeric(df[col], errors="coerce").astype("Int64")
    df["UF_cod"] = df["Estrato"].astype(str).str.strip().str[:2].astype(int)
    df["UF"]     = df["UF_cod"].map(UF_MAP)
    df["Regiao"] = df["UF_cod"].map(REGIAO_MAP)
    df["Sexo_label"] = df["Sexo"].map(SEXO_MAP)
    df["Raca_label"] = df["Raca"].map(RACA_MAP)
    df["Escol_label"] = df["Escolaridade"].map(ESCOL_MAP)
    df["Faixa_Etaria"] = pd.cut(
        df["Idade"],
        bins=[14, 17, 20, 24, 29],
        labels=["15–17", "18–20", "21–24", "25–29"],
    )
    df = df[df["Raca"].isin(RACA_MAP.keys())].copy()
    return df

df_full = carregar_dados()

# ── Sidebar ────────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 🔎 Filtros")
    st.markdown("---")

    regioes_disp = sorted(df_full["Regiao"].dropna().unique())
    regioes_sel = st.multiselect(
        "Região", options=regioes_disp, default=regioes_disp, key="reg"
    )

    ufs_disp = sorted(
        df_full[df_full["Regiao"].isin(regioes_sel)]["UF"].dropna().unique()
    )
    ufs_sel = st.multiselect(
        "Estado (UF)", options=ufs_disp, default=ufs_disp, key="uf"
    )

    idade_range = st.slider("Faixa Etária", min_value=15, max_value=29, value=(15, 29))

    sexos_sel = st.multiselect(
        "Sexo", options=["Masculino", "Feminino"],
        default=["Masculino", "Feminino"], key="sex"
    )

    faixas_disp = ["15–17", "18–20", "21–24", "25–29"]
    faixas_sel = st.multiselect(
        "Grupo Etário", options=faixas_disp, default=faixas_disp, key="fet"
    )

    st.markdown("---")
    st.markdown(
        "<p style='font-size:0.68rem;opacity:0.6;'>Fonte: PNAD Contínua 2023 · IBGE<br>"
        "Estimativas ponderadas pelo peso amostral</p>",
        unsafe_allow_html=True,
    )

# ── Aplicar filtros ────────────────────────────────────────────────────────────
df = df_full[
    df_full["UF"].isin(ufs_sel) &
    df_full["Sexo_label"].isin(sexos_sel) &
    df_full["Idade"].between(idade_range[0], idade_range[1]) &
    df_full["Faixa_Etaria"].isin(faixas_sel)
].copy()

# ── Helpers ────────────────────────────────────────────────────────────────────
def taxa_pond(sub, col="NemNem"):
    w = sub["Peso_Amostral"].sum()
    return sub[sub[col] == 1]["Peso_Amostral"].sum() / w * 100 if w > 0 else 0

def fmt_M(n):   return f"{n/1e6:.1f}M"
def fmt_pct(n): return f"{n:.1f}%"

def card(col, label, value, color="#E84855"):
    col.markdown(
        f'<div class="kpi-card" style="border-top-color:{color}">'
        f'<span class="kpi-label">{label}</span>'
        f'<span class="kpi-value">{value}</span></div>',
        unsafe_allow_html=True,
    )

PLOTLY_LAYOUT = dict(
    plot_bgcolor="white",
    paper_bgcolor="white",
    font_family="sans-serif",
    font_color="#2D3748",
    margin=dict(l=8, r=8, t=30, b=8),
)

# ── KPIs ───────────────────────────────────────────────────────────────────────
total_w  = df["Peso_Amostral"].sum()
nn_w     = df[df["NemNem"] == 1]["Peso_Amostral"].sum()
taxa_g   = nn_w / total_w * 100 if total_w > 0 else 0
taxa_fem = taxa_pond(df[df["Sexo"] == 2])
taxa_mas = taxa_pond(df[df["Sexo"] == 1])

df_nn = df[df["NemNem"] == 1].copy()
df_nn_r = df_nn[df_nn["Renda_Domiciliar_PC"].notna()].copy()
pct_baixa = (
    df_nn_r[df_nn_r["Renda_Domiciliar_PC"] <= SM_2023 / 2]["Peso_Amostral"].sum()
    / df_nn_r["Peso_Amostral"].sum() * 100
    if len(df_nn_r) > 0 else 0
)

# ── Taxa por UF ────────────────────────────────────────────────────────────────
uf_rows = []
for uf, sub in df.groupby("UF"):
    uf_rows.append({
        "UF": uf,
        "Taxa": taxa_pond(sub),
        "Regiao": sub["Regiao"].iloc[0],
    })
df_uf = pd.DataFrame(uf_rows).sort_values("Taxa", ascending=True)

# ── Cabeçalho ──────────────────────────────────────────────────────────────────
st.markdown("# 📊 Jovens Nem-Nem no Brasil")
st.caption(
    "Jovens de 15 a 29 anos que **não estudam e não trabalham** · PNAD Contínua 2023 · IBGE"
)
st.markdown("---")

# ── Tabs ───────────────────────────────────────────────────────────────────────
tab1, tab2, tab3 = st.tabs(["🗺️  Visão Geral", "👥  Perfil dos Jovens", "📄  Sumário Executivo"])

# ═══════════════════════════════════════════════════════════════════════════════
# TAB 1 — Visão Geral
# ═══════════════════════════════════════════════════════════════════════════════
with tab1:
    c1, c2, c3, c4 = st.columns(4)
    card(c1, "Total de Jovens (est.)", fmt_M(total_w), "#1A2745")
    card(c2, "Jovens Nem-Nem (est.)",  fmt_M(nn_w),   "#E84855")
    card(c3, "Taxa Nem-Nem",           fmt_pct(taxa_g), "#E84855")
    card(c4, "Renda ≤ ½ SM",          fmt_pct(pct_baixa), "#F7A844")

    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown('<p class="section-title">Taxa Nem-Nem por Estado</p>', unsafe_allow_html=True)
    st.markdown(
        '<p class="section-sub">Percentual ponderado de jovens que não estudam e não trabalham, '
        'ordenado da maior para a menor taxa. Cores por grande região.</p>',
        unsafe_allow_html=True,
    )

    fig1 = px.bar(
        df_uf,
        x="Taxa", y="UF",
        color="Regiao",
        color_discrete_map=CORES_REGIAO,
        orientation="h",
        height=620,
        text=df_uf["Taxa"].apply(lambda x: f"{x:.1f}%"),
        labels={"Taxa": "Taxa Nem-Nem (%)", "UF": "", "Regiao": "Região"},
    )
    fig1.update_traces(textposition="outside", textfont_size=10)
    fig1.update_layout(
        **PLOTLY_LAYOUT,
        legend_title="Região",
        xaxis=dict(showgrid=True, gridcolor="#EDF2F7", title="Taxa Nem-Nem (%)"),
        yaxis=dict(tickfont_size=11),
    )
    st.plotly_chart(fig1, use_container_width=True)

# ═══════════════════════════════════════════════════════════════════════════════
# TAB 2 — Perfil dos Jovens
# ═══════════════════════════════════════════════════════════════════════════════
with tab2:
    # ── Linha 1: Gênero x Região  |  Composição racial ─────────────────────────
    r1c1, r1c2 = st.columns(2)

    with r1c1:
        st.markdown('<p class="section-title">Taxa Nem-Nem por Gênero e Região</p>', unsafe_allow_html=True)
        st.markdown(
            '<p class="section-sub">Diferença percentual entre homens e mulheres nas 5 grandes regiões</p>',
            unsafe_allow_html=True,
        )
        gr_rows = []
        for reg, sub_r in df.groupby("Regiao"):
            for sexo_c, sexo_l in SEXO_MAP.items():
                if sexo_l in sexos_sel:
                    sub = sub_r[sub_r["Sexo"] == sexo_c]
                    if len(sub) > 0:
                        gr_rows.append({"Região": reg, "Sexo": sexo_l, "Taxa": taxa_pond(sub)})

        df_gr = pd.DataFrame(gr_rows)
        fig2 = px.bar(
            df_gr, x="Região", y="Taxa", color="Sexo", barmode="group",
            color_discrete_map={"Masculino": "#2E86AB", "Feminino": "#E84855"},
            text=df_gr["Taxa"].apply(lambda x: f"{x:.1f}%") if len(df_gr) > 0 else [],
            labels={"Taxa": "Taxa Nem-Nem (%)"},
            height=340,
        )
        fig2.update_traces(textposition="outside", textfont_size=9)
        fig2.update_layout(
            **PLOTLY_LAYOUT,
            legend_title="Sexo",
            yaxis=dict(showgrid=True, gridcolor="#EDF2F7"),
        )
        st.plotly_chart(fig2, use_container_width=True)

    with r1c2:
        st.markdown('<p class="section-title">Composição Racial dos Jovens Nem-Nem</p>', unsafe_allow_html=True)
        st.markdown(
            '<p class="section-sub">Distribuição percentual ponderada por raça/cor dentro do grupo Nem-Nem</p>',
            unsafe_allow_html=True,
        )
        raca_comp = (
            df_nn.groupby("Raca_label")["Peso_Amostral"]
            .sum().reset_index()
            .rename(columns={"Peso_Amostral": "Peso"})
        )
        raca_comp["Pct"] = raca_comp["Peso"] / raca_comp["Peso"].sum() * 100

        fig3 = go.Figure(go.Pie(
            labels=raca_comp["Raca_label"],
            values=raca_comp["Pct"],
            hole=0.48,
            marker_colors=[CORES_RACA.get(r, "#999") for r in raca_comp["Raca_label"]],
            textinfo="label+percent",
            textfont_size=11,
            sort=True,
        ))
        fig3.update_layout(
            **PLOTLY_LAYOUT,
            showlegend=False,
            height=340,
        )
        st.plotly_chart(fig3, use_container_width=True)

    st.markdown("---")

    # ── Linha 2: Escolaridade  |  Renda ────────────────────────────────────────
    r2c1, r2c2 = st.columns(2)

    with r2c1:
        st.markdown('<p class="section-title">Escolaridade: Nem-Nem vs Demais Jovens</p>', unsafe_allow_html=True)
        st.markdown(
            '<p class="section-sub">Distribuição percentual por nível de instrução em cada grupo</p>',
            unsafe_allow_html=True,
        )

        def dist_escol(sub):
            w = sub["Peso_Amostral"].sum()
            return (
                sub.groupby("Escol_label")["Peso_Amostral"]
                .sum().reindex(ESCOL_ORDER).fillna(0) / w * 100
            )

        d_nn  = dist_escol(df[df["NemNem"] == 1]).reset_index()
        d_dem = dist_escol(df[df["NemNem"] == 0]).reset_index()
        d_nn.columns  = ["Escolaridade", "Pct"]
        d_dem.columns = ["Escolaridade", "Pct"]
        d_nn["Grupo"]  = "Nem-Nem"
        d_dem["Grupo"] = "Demais jovens"
        df_esc = pd.concat([d_nn, d_dem])

        fig4 = px.bar(
            df_esc, x="Pct", y="Escolaridade", color="Grupo",
            barmode="group", orientation="h",
            color_discrete_map={"Nem-Nem": "#E84855", "Demais jovens": "#2E86AB"},
            text=df_esc["Pct"].apply(lambda x: f"{x:.0f}%"),
            category_orders={"Escolaridade": ESCOL_ORDER},
            labels={"Pct": "Distribuição (%)", "Escolaridade": ""},
            height=340,
        )
        fig4.update_traces(textposition="outside", textfont_size=8)
        fig4.update_layout(
            **PLOTLY_LAYOUT,
            legend_title="Grupo",
            xaxis=dict(showgrid=True, gridcolor="#EDF2F7"),
        )
        st.plotly_chart(fig4, use_container_width=True)

    with r2c2:
        st.markdown('<p class="section-title">Renda Domiciliar Per Capita dos Nem-Nem</p>', unsafe_allow_html=True)
        st.markdown(
            f'<p class="section-sub">Distribuição por faixa de renda · SM 2023 = R$ {SM_2023:,.0f}</p>',
            unsafe_allow_html=True,
        )

        df_nn_r2 = df_nn[df_nn["Renda_Domiciliar_PC"].notna()].copy()
        df_nn_r2["Faixa_Renda"] = pd.cut(
            df_nn_r2["Renda_Domiciliar_PC"],
            bins=[-0.01, 0, 330, 660, 1320, 2640, float("inf")],
            labels=["Sem renda", "< ¼ SM", "¼–½ SM", "½–1 SM", "1–2 SM", "> 2 SM"],
        )
        fx_dist = (
            df_nn_r2.groupby("Faixa_Renda", observed=True)["Peso_Amostral"]
            .sum().reset_index()
        )
        fx_dist["Pct"] = fx_dist["Peso_Amostral"] / fx_dist["Peso_Amostral"].sum() * 100

        fig5 = px.bar(
            fx_dist, x="Faixa_Renda", y="Pct",
            color="Faixa_Renda",
            color_discrete_sequence=["#2D3748","#E84855","#F7965A","#F7C948","#3BB273","#2E86AB"],
            text=fx_dist["Pct"].apply(lambda x: f"{x:.1f}%"),
            labels={"Pct": "% dos Nem-Nem", "Faixa_Renda": "Faixa de Renda"},
            height=340,
        )
        fig5.update_traces(textposition="outside", textfont_size=10, showlegend=False)
        fig5.update_layout(
            **PLOTLY_LAYOUT,
            showlegend=False,
            yaxis=dict(showgrid=True, gridcolor="#EDF2F7"),
        )
        st.plotly_chart(fig5, use_container_width=True)

# ═══════════════════════════════════════════════════════════════════════════════
# TAB 3 — Sumário Executivo
# ═══════════════════════════════════════════════════════════════════════════════
with tab3:
    col_txt, col_kpi = st.columns([2, 1])

    # top/bottom 3 estados
    top3   = df_uf.sort_values("Taxa", ascending=False).head(3)
    bot3   = df_uf.sort_values("Taxa", ascending=True).head(3)
    top3_s = ", ".join([f"**{r.UF}** ({r.Taxa:.1f}%)" for r in top3.itertuples()])
    bot3_s = ", ".join([f"**{r.UF}** ({r.Taxa:.1f}%)" for r in bot3.itertuples()])

    with col_txt:
        st.markdown("## Sumário Executivo")
        st.markdown(
            "**Painel da Juventude Nem-Nem · PNAD Contínua 2023 · IBGE**  \n"
            "Jovens de 15 a 29 anos que não frequentam escola e não participam do mercado de trabalho."
        )
        st.markdown("---")

        st.markdown(f"""
### 1 · Dimensão do fenômeno

Com base na amostra ponderada, estima-se que **{fmt_M(nn_w)} jovens** estejam na condição
Nem-Nem em 2023 — equivalente a **{fmt_pct(taxa_g)}** do total de jovens de 15 a 29 anos.

---

### 2 · Desigualdade de gênero

Mulheres registram taxa de **{fmt_pct(taxa_fem)}** contra **{fmt_pct(taxa_mas)}** dos homens.
A diferença é explicada em parte pelo trabalho doméstico não remunerado e pela maternidade
precoce, que afastam as jovens tanto da escola quanto do mercado formal.

---

### 3 · Concentração geográfica

Os estados com maior taxa Nem-Nem são {top3_s}. Regiões Norte e Nordeste concentram os piores
indicadores, refletindo desigualdades históricas de oferta de emprego e infraestrutura educacional.
Os menores índices aparecem em {bot3_s}.

---

### 4 · Desigualdade racial

Jovens **pardos e pretos** representam a esmagadora maioria do grupo Nem-Nem,
evidenciando que raça e vulnerabilidade social caminham juntas no Brasil.

---

### 5 · Escolaridade como fator de risco

A concentração do grupo Nem-Nem ocorre predominantemente entre jovens com ensino
fundamental incompleto e médio completo — indicando que a ruptura do percurso
educacional antecede (ou coincide com) a saída do mercado de trabalho.

---

### 6 · Renda e pobreza

**{fmt_pct(pct_baixa)}** dos jovens Nem-Nem vivem em famílias com renda per capita de até
½ salário mínimo (R$ 660). A inatividade está fortemente associada à pobreza e à falta
de redes de suporte.

---

### Recomendações de política pública

1. **Reinserção escolar** para jovens de 18–24 anos que deixaram o ensino médio, com bolsas de permanência.
2. **Aprendizagem profissional** com recorte prioritário para mulheres e jovens negros.
3. **Transferência de renda condicionada** à frequência escolar nas regiões Norte e Nordeste.
4. **Apoio à maternidade** (creches, licenças) para reduzir a barreira de entrada das jovens mães.
""")

    with col_kpi:
        st.markdown("### Indicadores-chave")

        kpis = [
            ("Total de jovens (est.)",    fmt_M(total_w),   "#1A2745"),
            ("Jovens Nem-Nem (est.)",      fmt_M(nn_w),      "#E84855"),
            ("Taxa geral Nem-Nem",         fmt_pct(taxa_g),  "#E84855"),
            ("Taxa feminina",              fmt_pct(taxa_fem),"#9B5DE5"),
            ("Taxa masculina",             fmt_pct(taxa_mas),"#2E86AB"),
            ("Renda ≤ ½ SM",              fmt_pct(pct_baixa),"#F7A844"),
        ]

        for label, value, color in kpis:
            st.markdown(
                f'<div class="kpi-card" style="border-top-color:{color};margin-bottom:10px">'
                f'<span class="kpi-label">{label}</span>'
                f'<span class="kpi-value" style="font-size:1.5rem">{value}</span></div>',
                unsafe_allow_html=True,
            )

        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown(
            "<p style='font-size:0.7rem;color:#718096;'>"
            "Fonte: IBGE — PNAD Contínua 2023.<br>"
            "Estimativas ponderadas pelo Peso Amostral.<br>"
            "Recorte: jovens de 15 a 29 anos.</p>",
            unsafe_allow_html=True,
        )
