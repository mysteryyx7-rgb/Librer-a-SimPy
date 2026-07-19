import random
import simpy

# Configuración de la simulación
SEMILLA = 42
NUM_CAJEROS = 2
TIEMPO_LLEGADA_PROMEDIO = 3.0    # Llega un cliente cada 3 minutos en promedio
TIEMPO_ATENCION_PROMEDIO = 5.0   # Cada cajero tarda 5 minutos en promedio
TIEMPO_SIMULACION = 60          # Simulación por 60 minutos

# Lista para almacenar los tiempos de espera de los clientes
tiempos_espera = []

def cliente(env, nombre, banco):
    """Proceso que representa el comportamiento de un cliente en el banco."""
    llegada = env.now
    print(f"{llegada:7.2f} min: {nombre} llega al banco.")
    
    # Solicitar un cajero (Resource)
    with banco.request() as peticion:
        # Esperar a que el cajero esté disponible
        yield peticion
        
        espera = env.now - llegada
        tiempos_espera.append(espera)
        print(f"{env.now:7.2f} min: {nombre} es atendido después de esperar {espera:5.2f} min.")
        
        # Simular el tiempo que toma atender al cliente
        tiempo_servicio = random.expovariate(1.0 / TIEMPO_ATENCION_PROMEDIO)
        yield env.timeout(tiempo_servicio)
        
        print(f"{env.now:7.2f} min: {nombre} termina su trámite y sale del banco.")

def generador_clientes(env, banco):
    """Proceso que genera clientes de manera continua según una tasa de llegada."""
    i = 0
    while True:
        # Esperar un intervalo de tiempo antes de la llegada del siguiente cliente
        intervalo = random.expovariate(1.0 / TIEMPO_LLEGADA_PROMEDIO)
        yield env.timeout(intervalo)
        
        i += 1
        env.process(cliente(env, f"Cliente {i}", banco))

# Ejecución de la simulación
print("--- INICIANDO SIMULACIÓN DE FILA EN EL BANCO ---")
random.seed(SEMILLA)

# Crear el entorno de simulación
env = simpy.Environment()

# Crear el recurso (cajeros del banco)
banco = simpy.Resource(env, capacity=NUM_CAJEROS)

# Registrar el proceso generador de clientes
env.process(generador_clientes(env, banco))

# Ejecutar la simulación
env.run(until=TIEMPO_SIMULACION)

# Estadísticas finales
print("\n--- ESTADÍSTICAS ---")
print(f"Total de clientes que llegaron a ser atendidos: {len(tiempos_espera)}")
if tiempos_espera:
    espera_promedio = sum(tiempos_espera) / len(tiempos_espera)
    print(f"Tiempo de espera promedio en fila: {espera_promedio:.2f} minutos")
    print(f"Tiempo de espera máximo registrado: {max(tiempos_espera):.2f} minutos")
else:
    print("Ningún cliente fue atendido durante la simulación.")
