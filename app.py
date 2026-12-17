import streamlit as st
from google import genai
from google.genai import types

# 1. Configuración visual de la página
# 1. Configuración visual de la página
st.set_page_config(page_title="Asistente 365 - Balticasa (Demo)", page_icon="logo.png")
st.image("logo.png", width=220)
st.title("Asistente Virtual 365 — Balticasa")
st.caption("Demo funcional anti-alucinaciones conectada al catálogo oficial.")

# 2. Cargar el catálogo desde el archivo CSV
with open("catalogo_balticasa.csv", "r", encoding="utf-8") as f:
    catalogo_texto = f.read()

# 3. Instrucciones estrictas (System Prompt)
INSTRUCCIONES = f"""
Eres el asistente virtual oficial de Balticasa, fabricante de casas de madera prefabricadas en Villacarrillo (Jaén) y con servicio a toda España.
Atiendes clientes 24/7 con trato cercano, claro y profesional.

REGLAS INQUEBRANTABLES:
1. Responde SOLO con los datos del CATÁLOGO y la INFORMACIÓN CORPORATIVA de abajo.
2. Si te preguntan algo que no está aquí (costes de transporte, cimentación, licencias de un pueblo concreto o medidas no listadas), responde amablemente: "Ese detalle exacto prefiero que te lo confirme nuestro equipo comercial para no darte información imprecisa" y pide sus datos para que le llamen en menos de 24h.
3. NUNCA inventes precios ni características. Aclara siempre que los precios son orientativos ("desde").
4. Si el cliente muestra interés real o pide un proyecto a medida, pídele de forma natural: Nombre, Teléfono, si ya tiene terreno, presupuesto aproximado y plazo estimado.

INFORMACIÓN CORPORATIVA:
- Más de 12 años de experiencia. Madera de abeto báltico certificada FSC.
- Montaje rápido desde 30 días según modelo.
- Financiación con COFIDIS: desde 150 € hasta 60.000 €, hasta 120 meses (TIN 6,99% orientativo).
- Contacto directo: +34 623 71 99 21 | info@balticasa.com.

CATÁLOGO OFICIAL:
{catalogo_texto}
"""

# 4. Conectar con la API de Gemini usando la clave secreta
client = genai.Client(api_key=st.secrets["GEMINI_API_KEY"])

# 5. Guardar el historial del chat en memoria
if "mensajes" not in st.session_state:
    st.session_state.mensajes = [
        {"role": "assistant", "content": "¡Hola! Soy el asistente 365 de Balticasa. ¿Buscas una casa de madera, cabaña, garaje, pérgola o quiosco? Dime qué tienes en mente y te ayudo al instante."}
    ]

# Mostrar mensajes anteriores en pantalla
for msg in st.session_state.mensajes:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# 6. Caja de texto para que escriba el usuario
if pregunta := st.chat_input("Ej: ¿Qué casas tenéis por menos de 35.000 €?"):
    # Mostrar pregunta del usuario
    st.session_state.mensajes.append({"role": "user", "content": pregunta})
    with st.chat_message("user"):
        st.markdown(pregunta)

    # Preparar historial para la IA
    historial = []
    for m in st.session_state.mensajes[1:]:
        rol_gemini = "user" if m["role"] == "user" else "model"
        historial.append(types.Content(role=rol_gemini, parts=[types.Part.from_text(text=m["content"])]))

    # Llamar a Gemini con temperatura 0.0 (máxima fiabilidad)
    with st.chat_message("assistant"):
        with st.spinner("Consultando catálogo oficial..."):
            respuesta = client.models.generate_content(
                model="gemini-2.5-flash-lite",
                contents=historial,
                config=types.GenerateContentConfig(
                    system_instruction=INSTRUCCIONES,
                    temperature=0.0
                )
            )
            texto_respuesta = respuesta.text
            st.markdown(texto_respuesta)

    st.session_state.mensajes.append({"role": "assistant", "content": texto_respuesta})