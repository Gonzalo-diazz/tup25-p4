import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

# 1. Configuración de la Página
st.set_page_config(
    page_title="Reporte de productos",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Configuración de la barra lateral
st.sidebar.title("Configuración")

# Selector de archivo CSV
uploaded_file = st.sidebar.file_uploader(
    "Seleccioná un CSV",
    type=['csv']
)

# Validación inicial - Si no hay archivo
if uploaded_file is None:
    st.info("Subí un archivo CSV desde la barra lateral para comenzar.")
    st.stop()

# Cargar datos
try:
    df = pd.read_csv(uploaded_file)
    if not {'año', 'mes', 'producto', 'cantidad', 'ingreso', 'costo'}.issubset(df.columns):
        st.error("El archivo CSV debe contener las columnas: año, mes, producto, cantidad, ingreso y costo")
        st.stop()
    
    # Limpiar datos
    df = df.dropna()  # Eliminar filas con valores nulos
    
    # Validar tipos de datos
    df['año'] = pd.to_numeric(df['año'], errors='coerce')
    df['mes'] = pd.to_numeric(df['mes'], errors='coerce')
    df['cantidad'] = pd.to_numeric(df['cantidad'], errors='coerce')
    df['ingreso'] = pd.to_numeric(df['ingreso'], errors='coerce')
    df['costo'] = pd.to_numeric(df['costo'], errors='coerce')
    
    # Filtrar filas inválidas
    df = df.dropna()
    
    # Obtener años disponibles y ordenarlos
    años_disponibles = sorted(df['año'].unique().astype(int))
    
    # Selector de año
    año_seleccionado = st.sidebar.selectbox(
        "Seleccioná un año",
        años_disponibles
    )

    # Filtrar datos por año
    df_año = df[df['año'] == año_seleccionado]

except Exception as e:
    st.error(f"Error al procesar el archivo: {str(e)}")
    st.stop()

# Validación - Si no hay datos para el año seleccionado
if df_año.empty:
    st.warning("El año seleccionado no tiene datos para mostrar.")
    st.stop()

# Título principal
st.title("Informe de Productos 📈")
st.caption("Métricas resumidas y evolución de precios/costos por año y mes.")

# Procesar datos por producto
for producto in sorted(df_año['producto'].unique()):
    # Filtrar datos del producto
    df_producto = df_año[df_año['producto'] == producto]
    
    # Crear contenedor con borde
    with st.container():
        # Título del producto
        st.markdown(f"## :red[{producto}]")
        
        # Crear columnas
        col1, col2 = st.columns([0.3, 0.7])
        
        # Columna de métricas (izquierda, 30%)
        with col1:
            # Calcular métricas
            cantidad_total = df_producto['cantidad'].sum()
            precio_promedio = df_producto['ingreso'].sum() / df_producto['cantidad'].sum()
            costo_promedio = df_producto['costo'].sum() / df_producto['cantidad'].sum()
            
            # Mostrar métricas
            st.write(f"**Cantidad de ventas:** {cantidad_total:,.0f}")
            st.write(f"**Precio promedio:** {precio_promedio:.2f}")
            st.write(f"**Costo promedio:** {costo_promedio:.2f}")
        
        # Columna del gráfico
        with col2:
            # Preparar datos para el gráfico
            df_mensual = df_producto.groupby('mes').agg({
                'ingreso': 'sum',
                'costo': 'sum',
                'cantidad': 'sum'
            }).reset_index()
            
            # Calcular promedios mensuales
            df_mensual['precio_promedio'] = df_mensual['ingreso'] / df_mensual['cantidad']
            df_mensual['costo_promedio'] = df_mensual['costo'] / df_mensual['cantidad']
            
            # Ordenar por mes
            df_mensual = df_mensual.sort_values('mes')
            
            # Crear gráfico
            fig, ax = plt.subplots(figsize=(8, 3))
            
            # Líneas de precio y costo
            ax.plot(df_mensual['mes'], df_mensual['precio_promedio'], 
                   color='#1f77b4', marker='o', label='Precio promedio')
            ax.plot(df_mensual['mes'], df_mensual['costo_promedio'], 
                   color='#d62728', marker='o', label='Costo promedio')
            
            # Configuración del gráfico
            ax.set_title("Evolución de precio y costo promedio")
            ax.grid(True, linestyle='--', alpha=0.3)
            ax.legend(loc='best')
            ax.set_xlabel("Mes")
            ax.set_ylabel("Monto")
            
            # Mostrar el gráfico
            st.pyplot(fig)
            plt.close()
            
        # Línea separadora entre productos
        st.markdown("---")