# app_vendedores.py
# ----------------------------------------------------------
# Aplicación de Streamlit para analizar la base vendedores.csv
# ----------------------------------------------------------

import streamlit as st
import pandas as pd

# ----------------------------------------------------------
# Configuración básica de la página
# ----------------------------------------------------------
st.set_page_config(
    page_title="Dashboard de Vendedores",
    page_icon="📊",
    layout="wide"
)

# ----------------------------------------------------------
# Carga de datos desde CSV
# ----------------------------------------------------------
@st.cache_data
def cargar_datos(ruta: str):
    """
    Carga el archivo CSV y regresa un DataFrame de pandas.
    Se usa encoding latin1 porque el archivo fue generado desde Windows.
    """
    df = pd.read_csv(ruta, encoding="latin1")
    return df

# Cargar CSV
df = cargar_datos("vendedores.csv")

# ----------------------------------------------------------
# Preparación de datos
# ----------------------------------------------------------
df = df.copy()
df["NOMBRE_COMPLETO"] = df["NOMBRE"] + " " + df["APELLIDO"]
df["PORCENTAJE_VENTAS_%"] = df["PORCENTAJE DE VENTAS"] * 100

# ----------------------------------------------------------
# Barra lateral: filtros
# ----------------------------------------------------------
st.sidebar.title("Filtros")

# Filtro por región
regiones = ["Todas"] + sorted(df["REGION"].unique())
region_seleccionada = st.sidebar.selectbox(
    "Selecciona una región:",
    regiones
)

# Aplicar filtro
if region_seleccionada == "Todas":
    df_filtrado = df
else:
    df_filtrado = df[df["REGION"] == region_seleccionada]

# Botón de resumen rápido
if st.sidebar.button("Ver resumen rápido"):
    st.sidebar.write(f"Total de vendedores en filtro: {len(df_filtrado)}")
    st.sidebar.write(f"Total de unidades vendidas: {int(df_filtrado['UNIDADES VENDIDAS'].sum())}")
    st.sidebar.write(f"Total de ventas: {int(df_filtrado['VENTAS TOTALES'].sum())}")

# ----------------------------------------------------------
# Título principal
# ----------------------------------------------------------
st.title("Dashboard de Vendedores")
st.caption("Filtrado por región, gráficas de ventas y detalle por vendedor.")

# ----------------------------------------------------------
# 1. Tabla filtrada por región
# ----------------------------------------------------------
st.subheader("1. Tabla filtrada por región")
st.write(f"Región seleccionada: **{region_seleccionada}**")

st.dataframe(
    df_filtrado[[
        "REGION",
        "ID",
        "NOMBRE",
        "APELLIDO",
        "SALARIO",
        "UNIDADES VENDIDAS",
        "VENTAS TOTALES",
        "PORCENTAJE_VENTAS_%"
    ]].rename(columns={"PORCENTAJE_VENTAS_%": "PORCENTAJE DE VENTAS (%)"}),
    use_container_width=True
)

# ----------------------------------------------------------
# 2. Gráficas
# ----------------------------------------------------------
st.markdown("---")
st.subheader("2. Gráficas de Unidades Vendidas, Ventas Totales y Porcentaje de Ventas")

col_sel, _ = st.columns([2, 1])
with col_sel:
    tipo_agrupacion = st.radio(
        "Ver gráficas agrupadas por:",
        ("Región", "Vendedor"),
        horizontal=True
    )

# Dataset para gráficas
if tipo_agrupacion == "Región":
    df_graf = (
        df_filtrado.groupby("REGION", as_index=False)[
            ["UNIDADES VENDIDAS", "VENTAS TOTALES", "PORCENTAJE_VENTAS_%"]
        ].sum()
        .set_index("REGION")
    )
else:
    df_graf = (
        df_filtrado.groupby("NOMBRE_COMPLETO", as_index=False)[
            ["UNIDADES VENDIDAS", "VENTAS TOTALES", "PORCENTAJE_VENTAS_%"]
        ].sum()
        .set_index("NOMBRE_COMPLETO")
    )

col1, col2, col3 = st.columns(3)

with col1:
    st.write("Unidades Vendidas")
    st.bar_chart(df_graf["UNIDADES VENDIDAS"])

with col2:
    st.write("Ventas Totales")
    st.bar_chart(df_graf["VENTAS TOTALES"])

with col3:
    st.write("Porcentaje de Ventas (%)")
    st.bar_chart(df_graf["PORCENTAJE_VENTAS_%"])

# ----------------------------------------------------------
# 3. Datos de un vendedor específico
# ----------------------------------------------------------
st.markdown("---")
st.subheader("3. Datos detallados de un vendedor")

vendedores_lista = sorted(df_filtrado["NOMBRE_COMPLETO"].unique())
vendedor_seleccionado = st.selectbox(
    "Selecciona un vendedor:",
    vendedores_lista
)

df_vendedor = df_filtrado[df_filtrado["NOMBRE_COMPLETO"] == vendedor_seleccionado]

st.write("Datos completos del vendedor seleccionado:")
st.table(
    df_vendedor[[
        "REGION",
        "ID",
        "NOMBRE",
        "APELLIDO",
        "SALARIO",
        "UNIDADES VENDIDAS",
        "VENTAS TOTALES",
        "PORCENTAJE_VENTAS_%"
    ]].rename(columns={"PORCENTAJE_VENTAS_%": "PORCENTAJE DE VENTAS (%)"})
)

col_a, col_b, col_c = st.columns(3)
fila = df_vendedor.iloc[0]

with col_a:
    st.metric("Unidades Vendidas", int(fila["UNIDADES VENDIDAS"]))

with col_b:
    st.metric("Ventas Totales", int(fila["VENTAS TOTALES"]))

with col_c:
    st.metric("Porcentaje de Ventas (%)", f"{fila['PORCENTAJE_VENTAS_%']:.2f}%")

# ----------------------------------------------------------
# Nota final
# ----------------------------------------------------------
st.markdown("""
---
Usa la barra lateral para aplicar filtros y explorar los datos.
""")
