import os
import streamlit as st
from amadeus import Client, ResponseError
import google.generativeai as genai
import json

# Configuración de APIs con st.secrets
def configure_apis():
    # Amadeus
    try:
        amadeus = Client(
            client_id=st.secrets["AMADEUS_API_KEY"],
            client_secret=st.secrets["AMADEUS_API_SECRET"]
        )
    except Exception as e:
        st.error(f"Error configurando Amadeus: {e}")
        amadeus = None

    # Gemini
    try:
        genai.configure(api_key=st.secrets["GOOGLE_API_KEY"])
    except Exception as e:
        st.error(f"Error configurando Gemini: {e}")
        
    return amadeus

amadeus = configure_apis()

def buscar_datos_reales(origen, destino, fecha, adultos):
    """
    Busca vuelos y hoteles reales usando Amadeus API.
    """
    resultados = {
        "vuelos": [],
        "hoteles": []
    }
    
    if not amadeus:
        return resultados

    # Diccionario simple de ciudades a IATA (En producción esto debería ser más robusto o usar API)
    ciudades_iata = {
        "MADRID": "MAD", "BARCELONA": "BCN", "PARIS": "PAR", "LONDRES": "LON", 
        "NUEVA YORK": "NYC", "TOKIO": "TYO", "ROMA": "ROM", "BERLIN": "BER",
        "MIAMI": "MIA", "CANCUN": "CUN", "BUENOS AIRES": "BUE", "BOGOTA": "BOG",
        "CIUDAD DE MEXICO": "MEX", "LIMA": "LIM", "SANTIAGO": "SCL"
    }
    
    origen_code = ciudades_iata.get(origen.upper(), origen.upper()) # Fallback al input si no está en dict
    destino_code = ciudades_iata.get(destino.upper(), destino.upper())
    
    # 1. Buscar Vuelos
    try:
        response_flights = amadeus.shopping.flight_offers_search.get(
            originLocationCode=origen_code,
            destinationLocationCode=destino_code,
            departureDate=str(fecha),
            adults=adults,
            max=3
        )
        
        for flight in response_flights.data:
            precio = flight['price']['total']
            aerolinea = flight['validatingAirlineCodes'][0]
            # Simplificación para el itinerario
            resultados["vuelos"].append({
                "aerolinea": aerolinea,
                "precio": precio,
                "moneda": flight['price']['currency']
            })
            
    except ResponseError as error:
        print(f"Error buscando vuelos: {error}")
    except Exception as e:
        print(f"Error general en vuelos: {e}")

    # 2. Buscar Hoteles (2 pasos)
    try:
        # Paso 1: Obtener IDs de hoteles por ciudad
        response_hotels_city = amadeus.reference_data.locations.hotels.by_city.get(
            cityCode=destino_code
        )
        
        if response_hotels_city.data:
            # Tomamos los primeros 3 hoteles
            hotel_ids = [hotel['hotelId'] for hotel in response_hotels_city.data[:3]]
            
            # Paso 2: Obtener ofertas para esos hoteles
            if hotel_ids:
                response_hotel_offers = amadeus.shopping.hotel_offers_search.get(
                    hotelIds=','.join(hotel_ids),
                    adults=adults
                )
                
                for offer in response_hotel_offers.data:
                    nombre_hotel = offer['hotel']['name']
                    if 'offers' in offer and len(offer['offers']) > 0:
                        precio = offer['offers'][0]['price']['total']
                        moneda = offer['offers'][0]['price']['currency']
                        resultados["hoteles"].append({
                            "nombre": nombre_hotel,
                            "precio": precio,
                            "moneda": moneda
                        })
                        
    except ResponseError as error:
        print(f"Error buscando hoteles: {error}")
    except Exception as e:
        print(f"Error general en hoteles: {e}")

    return resultados

def generar_itinerario_ia(datos_usuario, datos_reales):
    """
    Genera un itinerario usando Gemini 1.5 Pro con datos reales si existen.
    """
    model = genai.GenerativeModel('gemini-1.5-pro')
    
    prompt = f"""
    Eres un experto agente de viajes de Travelers Destiny.
    
    DATOS DEL USUARIO:
    - Origen: {datos_usuario['origen']}
    - Destino: {datos_usuario['destino']}
    - Fecha: {datos_usuario['fecha']}
    - Presupuesto: {datos_usuario['presupuesto']}
    - Adultos: {datos_usuario['adultos']}
    
    DATOS REALES ENCONTRADOS (AMADEUS):
    {json.dumps(datos_reales, indent=2)}
    
    INSTRUCCIONES:
    Genera un itinerario detallado en formato JSON ESTRICTO.
    Usa los datos reales de vuelos y hoteles si están disponibles en la sección "DATOS REALES ENCONTRADOS". Si las listas están vacías, ESTIMA precios realistas y nombres de hoteles ficticios pero plausibles.
    
    El JSON debe tener la siguiente estructura:
    {{
        "resumen": "Resumen inspirador del viaje",
        "itinerario_dias": [
            {{ "dia": 1, "actividad": "Descripción detallada", "titulo": "Título del día" }},
            ...
        ],
        "sugerencias_hoteles": [
            {{ "nombre": "Nombre Hotel", "precio_estimado": "Precio", "descripcion": "Breve descripción" }}
        ],
        "vuelos_seleccionados": [
            {{ "aerolinea": "Aerolinea", "precio": "Precio", "trayecto": "Origen-Destino" }}
        ],
        "total_estimado": "Costo total estimado del viaje"
    }}
    
    NO incluyas bloques de código markdown (```json), SOLO el JSON puro.
    """
    
    try:
        response = model.generate_content(prompt)
        # Limpieza básica por si el modelo devuelve markdown
        text_response = response.text.replace("```json", "").replace("```", "").strip()
        return json.loads(text_response)
    except Exception as e:
        st.error(f"Error generando itinerario con IA: {e}")
        return None
