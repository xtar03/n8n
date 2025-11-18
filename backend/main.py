from fastapi import FastAPI, Request, HTTPException
from pydantic import BaseModel
import pymysql
import os
from datetime import datetime
from openai import OpenAI

# ---------------- CONFIG BD ----------------
DB_HOST = "TU_ENDPOINT_RDS"
DB_USER = "tu_usuario"
DB_PASS = "tu_password"
DB_NAME = "ia_operaciones_db"

# ---------------- CONFIG OPENAI ----------------
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "TU_API_KEY_AQUI")
client = OpenAI(api_key=OPENAI_API_KEY)

# ---------------- APP FASTAPI ----------------
app = FastAPI(title="API Operaciones IA")

class OperacionPayload(BaseModel):
    operacion: str
    ip_publica: str

def ejecutar_operacion(expresion: str) -> float:
    """
    Evalúa de forma limitada una expresión aritmética.
    Aquí podrías hacer algo más seguro que 'eval', pero para
    fines académicos lo dejamos sencillo.
    """
    try:
        # MUCHO OJO: eval es peligroso, normalmente no se usa en producción.
        resultado = eval(expresion)
        return float(resultado)
    except Exception as e:
        raise ValueError(f"Expresión inválida: {e}")

def obtener_mensaje_ia(operacion: str, resultado: float) -> str:
    """
    Usa OpenAI para dar una explicación en lenguaje natural.
    """
    prompt = f"""
    Explica en máximo 3 líneas, de forma sencilla,
    cómo se resuelve la siguiente operación matemática y su resultado:

    Operación: {operacion}
    Resultado: {resultado}
    Explica en español.
    """

    completion = client.responses.create(
        model="gpt-4.1-mini",
        input=prompt,
        max_output_tokens=150
    )
    return completion.output[0].content[0].text

def insertar_en_bd(ip_publica: str, operacion: str, resultado: float, user_agent: str):
    conn = None
    try:
        conn = pymysql.connect(
            host=DB_HOST,
            user=DB_USER,
            password=DB_PASS,
            database=DB_NAME
        )
        with conn.cursor() as cursor:
            cursor.callproc(
                "sp_insertar_operacion",
                (ip_publica, operacion, resultado, user_agent)
            )
        conn.commit()
    finally:
        if conn:
            conn.close()

@app.post("/api/operacion")
async def procesar_operacion(payload: OperacionPayload, request: Request):
    try:
        # 1) Obtener datos de la petición
        operacion = payload.operacion
        ip_publica = payload.ip_publica
        user_agent = request.headers.get("user-agent", "desconocido")

        # 2) Calcular resultado
        resultado = ejecutar_operacion(operacion)

        # 3) Llamar a OpenAI para explicación
        mensaje_ia = obtener_mensaje_ia(operacion, resultado)

        # 4) Guardar en BD (Stored Procedure)
        insertar_en_bd(ip_publica, operacion, resultado, user_agent)

        # 5) Responder al frontend
        return {
            "status": "ok",
            "operacion": operacion,
            "resultado": resultado,
            "mensaje_ia": mensaje_ia,
            "ip_publica": ip_publica,
            "fecha_hora": datetime.now().isoformat()
        }

    except ValueError as ve:
        raise HTTPException(status_code=400, detail=str(ve))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error interno: {e}")
