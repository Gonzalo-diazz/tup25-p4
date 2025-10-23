import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st
import numpy as np

# Configuración de la página
st.set_page_config(
    page_title="Reporte de productos",
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={
        'About': 'Aplicación de análisis de productos - Versión 2.0'
    }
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

# Validación - Si no hay datos para el año seleccionado
if df_año.empty:
    st.warning("El año seleccionado no tiene datos para mostrar.")
    st.stop()

# Título principal
st.title("Informe de Productos 📈")
st.caption("Métricas resumidas y evolución de precios/costos por año y mes.")

# Procesar datos por producto
productos_ordenados = sorted(df_año['producto'].unique())

# Selector de producto (opcional)
producto_seleccionado = st.sidebar.multiselect(
    "Filtrar productos (opcional)",
    productos_ordenados,
    default=productos_ordenados
)

# Si no hay productos seleccionados, mostrar todos
if not producto_seleccionado:
    producto_seleccionado = productos_ordenados

for producto in producto_seleccionado:
    # Filtrar datos del producto
    df_producto = df_año[df_año['producto'] == producto]
    
    # Calcular métricas
    ventas_totales = df_producto['cantidad'].sum()
    precio_promedio = df_producto['ingreso'].sum() / df_producto['cantidad'].sum()
    costo_promedio = df_producto['costo'].sum() / df_producto['cantidad'].sum()
    margen = ((precio_promedio - costo_promedio) / precio_promedio) * 100
    
    # Crear contenedor con borde y estilo
    with st.container():
        st.markdown(
            f"""
            <div style='padding: 1em; border-radius: 10px; background-color: rgba(240,240,240,0.2)'>
                <h2 style='color: #FF4B4B;'>{producto}</h2>
            </div>
            """,
            unsafe_allow_html=True
        )
        
        # Crear columnas
        col1, col2 = st.columns([0.3, 0.7])
        
        # Columna de métricas
        with col1:
            st.metric("Cantidad de ventas", f"{ventas_totales:,.0f}")
            st.metric("Precio promedio", f"${precio_promedio:.2f}")
            st.metric("Costo promedio", f"${costo_promedio:.2f}")
            st.metric("Margen de ganancia", f"{margen:.1f}%",
                     delta=f"{margen:.1f}%",
                     delta_color="normal")
        
        # Columna del gráfico
        with col2:
            # Preparar datos para el gráfico
            df_mensual = df_producto.groupby('mes').agg({
                'cantidad': 'sum',
                'ingreso': 'sum',
                'costo': 'sum'
            }).reset_index()
            
            # Asegurar que los meses estén ordenados correctamente
            df_mensual['mes'] = pd.to_numeric(df_mensual['mes'])
            df_mensual = df_mensual.sort_values('mes')
            
            df_mensual['precio_promedio'] = df_mensual['ingreso'] / df_mensual['cantidad']
            df_mensual['costo_promedio'] = df_mensual['costo'] / df_mensual['cantidad']
            
            # Crear gráfico
            fig, ax = plt.subplots(figsize=(10, 4))
            
            # Graficar líneas con estilo mejorado
            ax.plot(df_mensual['mes'], df_mensual['precio_promedio'], 
                   color='#1f77b4', marker='o', label='Precio promedio',
                   linewidth=2, markersize=8)
            ax.plot(df_mensual['mes'], df_mensual['costo_promedio'], 
                   color='#d62728', marker='o', label='Costo promedio',
                   linewidth=2, markersize=8)
            
            # Añadir área sombreada para el margen
            ax.fill_between(df_mensual['mes'],
                          df_mensual['precio_promedio'],
                          df_mensual['costo_promedio'],
                          alpha=0.2, color='green')
            
            # Mejorar estilo del gráfico
            ax.set_title('Evolución de precio y costo promedio', pad=20, size=14)
            ax.grid(True, linestyle='--', alpha=0.3)
            ax.legend(loc='upper right', bbox_to_anchor=(1.0, -0.1),
                     ncol=2, frameon=False)
            
            # Configurar ejes
            ax.set_xlabel('Mes', labelpad=10)
            ax.set_ylabel('Valor ($)', labelpad=10)
            
            # Ajustar márgenes
            plt.tight_layout()
            
            # Mostrar gráfico en Streamlit con tema claro/oscuro
            st.pyplot(fig)
            plt.close()
            
        
        # Agregar línea divisoria entre productos
        st.markdown("---")