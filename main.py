import numpy as np     
import pandas as pd     

from funciones.primer_funcion import funcion_machin
# 1. Extracción de Telemetría (Entrada)                                                                                                                                                                      
temperatura = input.get("temperature", 0)


presion = input.get("pressure", 0)
luminocidad = input.get("luminosity", 0)                                                                                        
luminosidad = input.get("luminosity", 0)    

# 2. Inicializar acumuladores en el estado persistente (Ventana móvil)  

MAX_WINDOW_SIZE = 10                                                       
if "temperatures" not in state:
    state["temperatures"] = []
if "pressures" not in state
    state["pressures"] = []  
if "alertas_enviadas" not in state:  
    state["alertas_enviadas"] = 0

# Agregar la lectura actual al historial
state["temperatures"].append(temperatura)
state["pressures"].append(presion)

# Mantener solo las últimas N lecturas para simular una ventana móvil 
if len(state["temperatures"]) > MAX_WINDOW_SIZE: 
    state["temperatures"].pop(0)
if len(state["pressures"]) > MAX_WINDOW_SIZE:                              
    state["pressures"].pop(0)                                   
# 3. Procesamiento Estadístico con NumPy & Pandas                                                                                                                                                            
lecturas_temp = state["temperatures"] 
lecturas_pres = state["pressures"]

# Calculamos estadísticas solo si tenemos suficientes lecturas en la ventana                                                                                                                                 
if len(lecturas_temp) >= 3:                                            
    # Convertimos los datos del estado a estructuras de Pandas y NumPy                                                                                                                                       
    df_temp = pd.Series(lecturas_temp)                                                  
    arr_pres = np.array(lecturas_pres)    

    # Métricas con Pandas                                                                                                                                                                                    
    temp_media = df_temp.mean() 
    temp_std = df_temp.std() 
    # Análisis de Tendencia (¿Está subiendo o bajando la temperatura?)                                                                                                                                       
    # Usamos la diferencia entre la lectura actual y la lectura anterior                                                                                                                                     
    trend = "Estable"                               
    if len(df_temp) >= 2: 
        diff = df_temp.iloc[-1] - df_temp.iloc[-2]       
        trend = "Subiendo ↗" if diff > 0.5 else ("Bajando ↘" if diff < -0.5 else "Estable →") 
    # Métricas con NumPy                                                                                                                                                                                     
    pres_max = np.max(arr_pres)
    pres_min = np.min(arr_pres)
    # 4. Guardar datos históricos analizados                                                                                                                                                                 
    save_historical("temp_promedio_movil", f"{temp_media:.2f} C°")
    save_historical("temp_desviacion_std", f"{temp_std:.2f}")
    save_historical("temp_tendencia", trend)
    save_historical("presion_maxima", f"{pres_max:.1f} hPa")

    print(f"[Análisis] Temp Media: {temp_media:.2f}°C | Tendencia: {trend} | Presión Max: {pres_max:.1f}")

    # 5. Lógica Inteligente de Alertas (Reducción de falso positivo usando promedio móvil)
    # En lugar de alertar por un pico de temperatura aislado (ruido),
    # alertamos si el promedio móvil de la ventana supera los 32.77 °C
    if temp_media > 32.77:
        state["alertas_enviadas"] += 1
        send_alert(
            f"Alerta #{state['alertas_enviadas']}: Promedio móvil de temp. elevado ({temp_media:.2f}°C)",
            type="error",
            title="Sobrecalentamiento Promedio"
        )
else:
    # Si aún no llenamos el historial mínimo
    save_historical("temp_h", f"{temperatura} C°")
    print(f"Recopilando muestras... ({len(lecturas_temp)}/{MAX_WINDOW_SIZE})")


UMBRAL_OSCURIDAD = 15.0 

print(f"Monitoreo actual -> Temp: {temperatura}°C | Presión: {presion} hPa | Luz: {luminosidad} lx")           
# 3. Condición de activación 
UBRAL_OSCURIDAD = 8.0 

if luminosidad < UBRAL_OSCURIDAD:        
    print("Detección de baja luminosidad (luces apagadas y ventana cerrada). Iniciando análisis con IA...")
    # 4. Crear un prompt contextual detallado para Gemini                                                                                                                                                    
    prompt = (                                                                                                                      
        f"El sensor reporta que la habitación está a oscuras (Luz: {luminosidad} lx). "
        f"Las variables de ambiente actuales son:\n"
        f"- Temperatura: {temperatura} °C\n"
        f"- Presión Atmosférica: {presion} hPa\n\n"
        f"Analiza si estos valores son seguros y confortables para una habitación cerrada "
        f"durante la noche o si hay alguna anomalía. Entrega tus sugerencias de confort en menos de 45 palabras."
    )
    
    # 5. Obtener respuesta de la IA
    analisis_ia = model_gen(prompt)
    print(f"Análisis de Gemini recibido: {analisis_ia}")
    
    # 6. Guardar el análisis en el historial para revisarlo en el UI del Profile
    save_historical("analisis_cuarto_cerrado", analisis_ia)
    save_historical("estado_luminosidad", "Baja (Oscuridad)")
    
    # 7. Construir y enviar el correo personalizado
    destinatario = get_secret("MY_PERSONAL_EMAIL")
    contenido_email = (
        f"REPORTE DE ALERTA DE AMBIENTE CERRADO\n"
        f"=====================================\n\n"
        f"Lecturas de Telemetría Registradas:\n"
        f"- Temperatura: {temperatura} °C\n"
        f"- Presión: {presion} hPa\n"
        f"- Luminosidad: {luminosidad} lx\n\n"
        f"Análisis de Seguridad y Confort (Gemini):\n"
        f"{analisis_ia}\n\n"
        f"--- Generado automáticamente por tu sistema IoT ---"
    )
    # Enviar el correo electrónico
    send_email_default(destinatario, contenido_email)
    print("Email de reporte enviado con éxito.")
else:
    print("El nivel de iluminación es nominal. No se requiere análisis de IA.")







