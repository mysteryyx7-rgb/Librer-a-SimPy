import random
import simpy

# Configuración de la simulación
SEMILLA = 42
NUM_DIAGNOSTICO = 1   # Cantidad de puestos de diagnóstico
NUM_MECANICOS = 2     # Cantidad de puestos de reparación
NUM_LAVADO = 1        # Cantidad de puestos de lavado

TIEMPO_LLEGADA_PROMEDIO = 12.0  # Llega un auto cada 12 minutos en promedio
TIEMPO_DIAGNOSTICO_MIN = 5.0
TIEMPO_DIAGNOSTICO_MAX = 10.0   # Diagnóstico toma entre 5 y 10 minutos
TIEMPO_REPARACION_MEDIO = 20.0  # Reparación toma 20 minutos en promedio
TIEMPO_LAVADO_MIN = 8.0
TIEMPO_LAVADO_MAX = 12.0        # Lavado toma entre 8 y 12 minutos

TIEMPO_SIMULACION = 120         # Simulación de 2 horas (120 minutos)

# Estadísticas de tiempos
tiempos_totales_taller = []
esperas_diagnostico = []
esperas_reparacion = []
esperas_lavado = []

def auto(env, nombre, taller):
    """Proceso que representa a un auto pasando por las tres etapas secuenciales del taller."""
    llegada_taller = env.now
    print(f"{llegada_taller:7.2f} min: {nombre} llega al taller.")
    
    # ---------------- ETAPA 1: DIAGNÓSTICO ----------------
    llegada_diag = env.now
    with taller['diagnostico'].request() as req:
        yield req
        espera_diag = env.now - llegada_diag
        esperas_diagnostico.append(espera_diag)
        if espera_diag > 0:
            print(f"{env.now:7.2f} min: {nombre} inicia diagnóstico tras esperar {espera_diag:5.2f} min.")
        else:
            print(f"{env.now:7.2f} min: {nombre} inicia diagnóstico directo.")
        
        tiempo_diag = random.uniform(TIEMPO_DIAGNOSTICO_MIN, TIEMPO_DIAGNOSTICO_MAX)
        yield env.timeout(tiempo_diag)
        print(f"{env.now:7.2f} min: {nombre} termina diagnóstico.")
        
    # ---------------- ETAPA 2: REPARACIÓN ----------------
    llegada_rep = env.now
    with taller['mecanico'].request() as req:
        yield req
        espera_rep = env.now - llegada_rep
        esperas_reparacion.append(espera_rep)
        if espera_rep > 0:
            print(f"{env.now:7.2f} min: {nombre} inicia reparación tras esperar {espera_rep:5.2f} min.")
        else:
            print(f"{env.now:7.2f} min: {nombre} inicia reparación directa.")
            
        tiempo_rep = random.expovariate(1.0 / TIEMPO_REPARACION_MEDIO)
        yield env.timeout(tiempo_rep)
        print(f"{env.now:7.2f} min: {nombre} termina reparación.")
        
    # ---------------- ETAPA 3: LAVADO ----------------
    llegada_lav = env.now
    with taller['lavado'].request() as req:
        yield req
        espera_lav = env.now - llegada_lav
        esperas_lavado.append(espera_lav)
        if espera_lav > 0:
            print(f"{env.now:7.2f} min: {nombre} inicia lavado tras esperar {espera_lav:5.2f} min.")
        else:
            print(f"{env.now:7.2f} min: {nombre} inicia lavado directo.")
            
        tiempo_lav = random.uniform(TIEMPO_LAVADO_MIN, TIEMPO_LAVADO_MAX)
        yield env.timeout(tiempo_lav)
        print(f"{env.now:7.2f} min: {nombre} termina lavado y sale del taller.")
        
    # Registrar tiempo total en el sistema
    tiempo_total = env.now - llegada_taller
    tiempos_totales_taller.append(tiempo_total)

def generador_autos(env, taller):
    """Proceso que genera la llegada de autos de manera continua."""
    i = 0
    while True:
        intervalo = random.expovariate(1.0 / TIEMPO_LLEGADA_PROMEDIO)
        yield env.timeout(intervalo)
        i += 1
        env.process(auto(env, f"Auto {i}", taller))

# Inicialización y ejecución
print("--- INICIANDO SIMULACIÓN DE TALLER MECÁNICO ---")
random.seed(SEMILLA)

env = simpy.Environment()

# Diccionario que almacena los recursos del taller (etapas secuenciales)
taller = {
    'diagnostico': simpy.Resource(env, capacity=NUM_DIAGNOSTICO),
    'mecanico': simpy.Resource(env, capacity=NUM_MECANICOS),
    'lavado': simpy.Resource(env, capacity=NUM_LAVADO)
}

# Registrar proceso de generación de vehículos
env.process(generador_autos(env, taller))

# Correr simulación
env.run(until=TIEMPO_SIMULACION)

# Impresión de estadísticas
print("\n--- ESTADÍSTICAS DEL TALLER ---")
print(f"Total de autos que completaron el proceso: {len(tiempos_totales_taller)}")
if tiempos_totales_taller:
    print(f"Tiempo total promedio en el taller: {sum(tiempos_totales_taller)/len(tiempos_totales_taller):.2f} minutos")
    print(f"Espera promedio en Diagnóstico: {sum(esperas_diagnostico)/len(esperas_diagnostico):.2f} minutos")
    print(f"Espera promedio en Reparación: {sum(esperas_reparacion)/len(esperas_reparacion):.2f} minutos")
    print(f"Espera promedio en Lavado: {sum(esperas_lavado)/len(esperas_lavado):.2f} minutos")
else:
    print("Ningún auto terminó todo el ciclo durante la simulación.")
