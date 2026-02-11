from supabase import create_client, Client
import streamlit as st
import json

def init_supabase():
    url = st.secrets["SUPABASE_URL"]
    key = st.secrets["SUPABASE_KEY"]
    return create_client(url, key)

def guardar_cotizacion(cliente, email, destino, json_resultado):
    """
    Guarda la cotización generada en Supabase.
    """
    supabase = init_supabase()
    
    try:
        data = {
            "cliente": cliente,
            "email": email,
            "destino": destino,
            "cotizacion_data": json_resultado # Supabase maneja JSONB si la columna lo permite
        }
        
        # Insertar en la tabla 'cotizaciones'
        response = supabase.table("cotizaciones").insert(data).execute()
        return True
    except Exception as e:
        print(f"Error guardando en base de datos: {e}")
        return False
