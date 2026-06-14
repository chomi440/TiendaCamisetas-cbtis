# Importamos las librerias
import streamlit as st
from pymongo import MongoClient
import pandas as pd

st.set_page_config(page_title="Tienda de Camisetas de Futbol", layout="centered")
URI = "mongodb+srv://ChomiGOD:77juventus@tiendac.prdrvkk.mongodb.net/?appName=TiendaC"

@st.cache_resource
def init_connection():
    return MongoClient(URI)

try:
    cliente = init_connection()
    db = cliente["Tienda_Camisetas_Futbol"]

    coleccion_camisetas = db["camisetas"]
    coleccion_envios = db["Envíos"]
    coleccion_ventas = db["Ventas"]
except Exception as e:
    st.error(f"Error al conectar la Base de Datos: {e}")

# Inicio del código
st.title("👕 Camisetas de Fútbol")
st.write("🤩 Descubre tus camisetas favoritas")

tab_camisetas, tab_envios, tab_ventas, tab_agregar, tab_editar, tab_eliminar, tab_grafica= st.tabs([
    "👕 Ver Camisetas",
    "🎁 Ver Envíos",
    "💵 Ver Ventas",
    "➕ Agregar Producto",
    "✏️ Editar Producto",
    "❌ Eliminar Producto",
    "📊 Gráfica"
])

# Tabla para visualizar la camisetas
with tab_camisetas:
    st.header("👕Camisetas")
    documentos = list(coleccion_camisetas.find())

    if documentos:
        datos = []
        for doc in documentos:
            dorsal = doc.get("Dorsal")
            datos.append({
                "ID": str(doc.get("id")),
                "Talla": str(doc.get("Talla")),
                "Equipo": str(doc.get("Nombre_equipo")),
                "Manga larga": str(doc.get("Manga_larga")),
                "Marca": str(doc.get("Marca")),
                "Dorsal": str(dorsal),
                "Versión": str(doc.get("Versión")),
                "Precio": str(doc.get("Precio"))
            })

        df = pd.DataFrame(datos)
        st.table(df)
    else:
        st.info("No hay productos todavía")
# Tabla para visualizar las ventas
with tab_ventas:
    st.header("💵 Ventas")
    documentos = list(coleccion_ventas.find())

    if documentos:
        datos = []
        for doc in documentos:
            datos.append({
                "ID": doc.get("id"),
                "Núm Venta": doc.get("Núm_venta"),
                "Precio Venta": doc.get("Precio_ventas"),
                "Método de Pago": doc.get("Método_pago"),
                "Fecha": doc.get("Fecha"),
                "Envío": doc.get("Envío"),
                "Cambio": doc.get("cambio"),
                "Cantidad": doc.get("cantidad")
           })

        df = pd.DataFrame(datos)
        st.table(df)
    else:
        st.info("No hay ventas registradas")
# Tabla para visualizar los Envíos
with tab_envios:
    st.header("🎁 Envíos")
    documentos = list(coleccion_envios.find())

    if documentos:
        datos = []
        for doc in documentos:
            datos.append({
                "ID": doc.get("id"),
                "Nombre": doc.get("nombre"),
                "Dirección": doc.get("dirección"),
                "Stock": doc.get("stock"),
                "Descuento": doc.get("descuento"),
                "Proveedor": doc.get("proveedores"),
                "Teléfono": doc.get("teléfono"),
                "Correo": doc.get("correo")
          })
        df = pd.DataFrame(datos)
        st.table(df)
    else:
        st.info("No hay registros")
# Agregar camisetas
with tab_agregar:
    st.header("➕ Agregar Camiseta")
    select1 = ["Chica", "Mediana", "Grande"]

    equipo = st.text_input("Nombre del equipo")
    talla = st.selectbox("Talla", select1)
    manga_larga = st.selectbox("Manga larga", ["Sí", "No"])
    marca = st.text_input("Marca")
    dorsal = st.text_input("Dorsal y Jugador")
    version = st.text_input("Versión")
    precio = st.number_input("Precio", min_value=0.0)

    if st.button("Guardar Camiseta"):
        if equipo and marca and version:
            coleccion_camisetas.insert_one({
                "Nombre_equipo": equipo,
                "Talla": talla,
                "Manga_larga": manga_larga,
                "Marca": marca,
                "Dorsal": dorsal,
                "Versión": version,
                "Precio": precio
            })

            st.success("✅ Camiseta agregada correctamente")
            st.rerun()
        else:
            st.error("Completa los campos obligatorios (equipo, marca y versión)")
# Eliminar camisetas
with tab_eliminar:
    st.header("❌ Eliminar Producto")
    documentos = list(coleccion_camisetas.find())

    if documentos:
        opciones = [
            f"{doc.get('Nombre_equipo', 'Sin equipo')} - {doc.get('Marca', 'Sin marca')}"
            for doc in documentos
        ]
        seleccion = st.selectbox(
            "Selecciona una camiseta para eliminar",
            opciones
        )

        if st.button("Eliminar Producto"):
            equipo, marca = seleccion.split(" - ")
            resultado = coleccion_camisetas.delete_one({
                "Nombre_equipo": equipo,
                "Marca": marca
            })

            if resultado.deleted_count > 0:
                st.success("✅ Producto eliminado correctamente")
                st.rerun()
            else:
                st.error(" No se encontró el producto")

    else:
        st.info(" No hay productos registrados")
# Editar camisetas
with tab_editar:
    st.header("✏️ Editar Producto")
    documentos = list(coleccion_camisetas.find())

    if documentos:
        opciones = [
            f"{doc.get('Nombre_equipo', 'Sin equipo')} - {doc.get('Marca', 'Sin marca')}"
            for doc in documentos
        ]
        seleccion = st.selectbox(
            "Selecciona una camiseta para editar",
            opciones
        )
        indice = opciones.index(seleccion)
        doc = documentos[indice]
        nuevo_equipo = st.text_input(
            "Nombre del equipo",
            value=doc.get("Nombre_equipo", "")
        )
        nueva_marca = st.text_input(
            "Marca",
            value=doc.get("Marca", "")
        )
        nuevo_precio = st.number_input(
            "Precio",
            min_value=0.0,
            value=float(doc.get("Precio", 0))
        )
        if st.button("Guardar Cambios"):

            coleccion_camisetas.update_one(
                {"_id": doc["_id"]},
                {
                    "$set": {
                        "Nombre_equipo": nuevo_equipo,
                        "Marca": nueva_marca,
                        "Precio": nuevo_precio
                    }
                }
            )
            st.success("✅ Producto actualizado correctamente")
            st.rerun()
    else:
            st.info("⚠️ No hay productos registrados")

# Grafica para visualizar los precios
with tab_grafica:
    st.header("📊 Gráfica de Precios")
    documentos = list(coleccion_camisetas.find())

    if documentos:
        datos = {
            doc.get("Nombre_equipo"): doc.get("Precio")
            for doc in documentos
        }
        st.bar_chart(datos)
    else:
        st.info("⚠️ No hay datos para mostrar")
