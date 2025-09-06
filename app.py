# app.py
import streamlit as st
import pandas as pd

# ===============================
# Configuración de página
# ===============================
st.set_page_config(
    page_title="Planner de Presupuesto de Boda",
    page_icon="💒",
    layout="centered"
)

# ===============================
# Presets (CLP, edítalos a gusto)
# Regla: SOLO "Banquetería" es por invitado.
# Todo el resto es costo fijo total.
# ===============================
PRESETS = {
    "Bariloche": {
        "nota": "Destino Bariloche (puede incluir vuelos/traslados elevados). Ajusta a tus cotizaciones.",
        "variables_por_invitado": [
            {"campo": "banqueteria_pp", "nombre": "Banquetería (por invitado)", "valor_sugerido": 55_000},
        ],
        "fijos": [
            {"campo": "lugar_arriendo", "nombre": "Lugar de arriendo", "valor_sugerido": 2_500_000},
            {"campo": "transporte",     "nombre": "Gastos de transporte", "valor_sugerido": 7_000_000},
            {"campo": "musica",         "nombre": "Música / DJ", "valor_sugerido": 1_200_000},
            {"campo": "fotografia",     "nombre": "Fotografía", "valor_sugerido": 1_500_000},
            {"campo": "decoracion",     "nombre": "Decoración", "valor_sugerido": 1_200_000},
            {"campo": "vestuario",      "nombre": "Vestuario Novios", "valor_sugerido": 1_800_000},
            {"campo": "partes",         "nombre": "Partes de matrimonio", "valor_sugerido": 250_000},
            {"campo": "argollas",       "nombre": "Argollas", "valor_sugerido": 700_000},
            {"campo": "ceremonia",      "nombre": "Ceremonia (juez/pastor)", "valor_sugerido": 300_000},
            {"campo": "otros",          "nombre": "Otros (imprevistos, etc.)", "valor_sugerido": 700_000},
            {"campo": "luna_miel",      "nombre": "Luna de miel", "valor_sugerido": 3_500_000},
        ],
    },
    "Viña / Campo (RM)": {
        "nota": "Viña/campo cerca de RM (traslados locales). Ajusta a tus cotizaciones.",
        "variables_por_invitado": [
            {"campo": "banqueteria_pp", "nombre": "Banquetería (por invitado)", "valor_sugerido": 45_000},
        ],
        "fijos": [
            {"campo": "lugar_arriendo", "nombre": "Lugar de arriendo", "valor_sugerido": 1_800_000},
            {"campo": "transporte",     "nombre": "Gastos de transporte", "valor_sugerido": 600_000},
            {"campo": "musica",         "nombre": "Música / DJ", "valor_sugerido": 800_000},
            {"campo": "fotografia",     "nombre": "Fotografía", "valor_sugerido": 1_200_000},
            {"campo": "decoracion",     "nombre": "Decoración", "valor_sugerido": 900_000},
            {"campo": "vestuario",      "nombre": "Vestuario Novios", "valor_sugerido": 1_500_000},
            {"campo": "partes",         "nombre": "Partes de matrimonio", "valor_sugerido": 200_000},
            {"campo": "argollas",       "nombre": "Argollas", "valor_sugerido": 500_000},
            {"campo": "ceremonia",      "nombre": "Ceremonia (juez/pastor)", "valor_sugerido": 150_000},
            {"campo": "otros",          "nombre": "Otros (imprevistos, etc.)", "valor_sugerido": 500_000},
            {"campo": "luna_miel",      "nombre": "Luna de miel", "valor_sugerido": 2_000_000},
        ],
    },
}

# ===============================
# Helpers
# ===============================
def fmt_monto(x: float) -> str:
    try:
        return f"$ {int(round(x, 0)):,}".replace(",", ".")
    except Exception:
        return str(x)

def calcular_totales(preset_nombre: str, n_invitados: int, valores_var_pp: dict, valores_fijos: dict) -> pd.DataFrame:
    cfg = PRESETS[preset_nombre]
    filas = []

    # Variables por invitado
    for cat in cfg["variables_por_invitado"]:
        campo = cat["campo"]
        nombre = cat["nombre"]
        unit = float(valores_var_pp.get(campo, cat["valor_sugerido"]))
        cantidad = max(int(n_invitados), 0)
        subtotal = unit * cantidad
        filas.append({
            "Grupo": "Variable por invitado",
            "Campo": campo,
            "Categoría": nombre,
            "Unidad": "persona",
            "Cantidad": cantidad,
            "Costo unitario (CLP)": unit,
            "Subtotal (CLP)": subtotal
        })

    # Fijos
    for cat in cfg["fijos"]:
        campo = cat["campo"]
        nombre = cat["nombre"]
        total = float(valores_fijos.get(campo, cat["valor_sugerido"]))
        filas.append({
            "Grupo": "Fijo",
            "Campo": campo,
            "Categoría": nombre,
            "Unidad": "total",
            "Cantidad": 1,
            "Costo unitario (CLP)": total,
            "Subtotal (CLP)": total
        })

    return pd.DataFrame(filas)

# ===============================
# UI
# ===============================
st.title("💒 Planner de Presupuesto de Boda")
st.caption(
    "Estructura lógica: **solo** los costos que escalan con asistentes se calculan por invitado (actualmente Banquetería). "
    "El resto son costos **fijos** del evento."
)

preset = st.selectbox("Tipo de boda (preset)", list(PRESETS.keys()))

col_a, col_b = st.columns([1, 2])
with col_a:
    n_invitados = st.number_input(
        "Número de invitados",
        min_value=0, max_value=2000, value=120, step=10,
        help="Afecta únicamente a las categorías 'por invitado' (Banquetería)."
    )
with col_b:
    st.markdown(f"**Nota del preset:** {PRESETS[preset]['nota']}")

st.divider()
st.subheader("🧮 Variables por invitado")
valores_var_pp = {}
for i, cat in enumerate(PRESETS[preset]["variables_por_invitado"]):
    valores_var_pp[cat["campo"]] = st.number_input(
        f"{cat['nombre']} — Costo por persona (CLP)",
        min_value=0.0,
        value=float(cat["valor_sugerido"]),
        step=1000.0,
        key=f"varpp_{preset}_{cat['campo']}_{i}",
        help="Costo que se multiplica por el número de invitados."
    )

st.subheader("🏷️ Costos fijos")
valores_fijos = {}
for i, cat in enumerate(PRESETS[preset]["fijos"]):
    valores_fijos[cat["campo"]] = st.number_input(
        f"{cat['nombre']} — Costo total (CLP)",
        min_value=0.0,
        value=float(cat["valor_sugerido"]),
        step=1000.0,
        key=f"fijo_{preset}_{cat['campo']}_{i}",
        help="Costo total del rubro (no depende del número de invitados)."
    )

# Cálculo
df = calcular_totales(preset, int(n_invitados), valores_var_pp, valores_fijos)
total = float(df["Subtotal (CLP)"].sum())
total_var = float(df.loc[df["Grupo"] == "Variable por invitado", "Subtotal (CLP)"].sum())
total_fijo = float(df.loc[df["Grupo"] == "Fijo", "Subtotal (CLP)"].sum())
costo_por_invitado = (total / n_invitados) if n_invitados > 0 else 0.0

# ===============================
# Sección: Resumen + Desglose visible
# ===============================
st.divider()
st.subheader("📌 Resumen y desglose")

# Métricas
m1, m2, m3 = st.columns(3)
m1.metric("Invitados", f"{n_invitados}")
m2.metric("Total estimado", fmt_monto(total))
m3.metric("Costo promedio por invitado", fmt_monto(costo_por_invitado))

# Composición (Fijo vs Por invitado)
share_var = (total_var / total) if total > 0 else 0
share_fijo = (total_fijo / total) if total > 0 else 0

st.caption(
    f"**Composición:** Fijo = {fmt_monto(total_fijo)} ({share_fijo:,.0%}) · "
    f"Por invitado = {fmt_monto(total_var)} ({share_var:,.0%})"
)

# Barra de composición (progresiva)
bar_container = st.container()
bar_cols = bar_container.columns([share_fijo if share_fijo > 0 else 0.0001,
                                  share_var if share_var > 0 else 0.0001])

with bar_cols[0]:
    st.markdown(f"**Fijo**  \n{fmt_monto(total_fijo)}  \n{share_fijo:,.0%}")
with bar_cols[1]:
    st.markdown(f"**Por invitado**  \n{fmt_monto(total_var)}  \n{share_var:,.0%}")

# Tabs para ver el desglose con claridad
tab_resumen, tab_grupo, tab_top = st.tabs(["🔍 Vista rápida", "📊 Desglose por grupo", "🏆 Top categorías"])

with tab_resumen:
    # Barras comparativas Fijo vs Por invitado
    df_group_plot = pd.DataFrame(
        {"Grupo": ["Fijo", "Por invitado"], "Monto": [total_fijo, total_var]}
    ).set_index("Grupo")
    st.bar_chart(df_group_plot, height=220)

with tab_grupo:
    # Tabla agregada por grupo
    df_group = df.groupby("Grupo", as_index=False)["Subtotal (CLP)"].sum()
    df_group["% del total"] = (df_group["Subtotal (CLP)"] / total * 100) if total > 0 else 0
    df_group_viz = df_group.copy()
    df_group_viz["Subtotal (CLP)"] = df_group_viz["Subtotal (CLP)"].map(fmt_monto)
    df_group_viz["% del total"] = df_group_viz["% del total"].map(lambda x: f"{x:,.1f}%")
    
    st.markdown("**Desglose agregado por grupo**")
    st.dataframe(df_group_viz, width='stretch')
    
    with st.expander("Detalle completo por rubro"):
        df_viz = df.copy()
        df_viz["Costo unitario (CLP)"] = df_viz["Costo unitario (CLP)"].map(fmt_monto)
        df_viz["Subtotal (CLP)"] = df_viz["Subtotal (CLP)"].map(fmt_monto)
        st.dataframe(df_viz, width='stretch')

with tab_top:
    # Top N categorías por costo
    df_top = df.sort_values("Subtotal (CLP)", ascending=False).reset_index(drop=True)
    top_n = max(1, min(10, len(df_top)))
    st.markdown(f"**Top {top_n} categorías por costo**")
    df_top_viz = df_top.head(top_n)[["Categoría", "Grupo", "Subtotal (CLP)"]].copy()
    st.dataframe(
        pd.DataFrame({
            "Categoría": df_top_viz["Categoría"],
            "Grupo": df_top_viz["Grupo"],
            "Subtotal (CLP)": df_top_viz["Subtotal (CLP)"].map(fmt_monto),
        }),
        width='stretch'
    )
    # Barra
    st.bar_chart(
        df_top.head(top_n).set_index("Categoría")["Subtotal (CLP)"],
        height=260
    )

# Exportar CSV
st.markdown("### ⬇️ Exportar")
csv = df.to_csv(index=False).encode("utf-8-sig")
st.download_button(
    "Descargar detalle en CSV",
    data=csv,
    file_name=f"presupuesto_boda_{preset.replace(' ', '_')}.csv",
    mime="text/csv"
)

# Utilidad
c1, c2 = st.columns(2)
with c1:
    if st.button("🔄 Reiniciar formulario"):
        st.session_state.clear()
        st.rerun()
with c2:
    st.info("Si algún rubro realmente escala por asistente (ej. **Bebidas por pax**), pásalo a la sección 'Variables por invitado'.")
