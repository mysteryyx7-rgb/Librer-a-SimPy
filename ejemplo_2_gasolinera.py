import random
import simpy

# Configuración de la simulación
SEMILLA = 42
CAPACIDAD_TANQUE = 1000       # Capacidad máxima del tanque central (litros)
NIVEL_INICIAL_TANQUE = 300    # Gasolina con la que inicia el tanque (litros)
UMBRAL_REABASTECIMIENTO = 100 # Nivel crítico para llamar a la pipa cisterna (litros)
CANTIDAD_REABASTECER = 700    # Litros que la pipa deposita al llegar
NUM_SURTIDORES = 2            # Surtidores disponibles para atención
TIEMPO_SIMULACION = 120       # Duración de la simulación (minutos)

# Control para evitar llamadas simultáneas a la pipa
pipa_en_camino = False

def control_tanque(env, tanque):
    """Monitorea el nivel del tanque y llama a la pipa cuando cae por debajo del umbral."""
    global pipa_en_camino
    while True:
        if tanque.level <= UMBRAL_REABASTECIMIENTO and not pipa_en_camino:
            pipa_en_camino = True
            print(f"{env.now:7.2f} min: ¡ALERTA! El tanque tiene {tanque.level:.1f}L. Llamando a la pipa cisterna...")
            # Iniciar el proceso de reabastecimiento en segundo plano
            env.process(reabastecer_tanque(env, tanque))
        yield env.timeout(1)  # Revisar el nivel cada minuto

def reabastecer_tanque(env, tanque):
    """Proceso de viaje e inyección de gasolina por parte de la pipa cisterna."""
    global pipa_en_camino
    # La pipa tarda 15 minutos en llegar
    yield env.timeout(15)
    
    litros_a_cargar = min(CANTIDAD_REABASTECER, tanque.capacity - tanque.level)
    yield tanque.put(litros_a_cargar)
    print(f"{env.now:7.2f} min: -> PIPA LLEGA. Se reabastecen {litros_a_cargar:.1f}L. Nivel actual del tanque: {tanque.level:.1f}L.")
    pipa_en_camino = False

def vehiculo(env, nombre, surtidores, tanque):
    """Proceso de llegada, fila en surtidor y carga de gasolina de un vehículo."""
    gas_necesitada = random.randint(20, 50)
    llegada = env.now
    print(f"{llegada:7.2f} min: {nombre} llega a la gasolinera. Necesita {gas_necesitada}L.")
    
    # Solicitar un surtidor (Resource)
    with surtidores.request() as peticion:
        yield peticion
        espera = env.now - llegada
        if espera > 0:
            print(f"{env.now:7.2f} min: {nombre} accede al surtidor después de esperar {espera:5.2f} min.")
        else:
            print(f"{env.now:7.2f} min: {nombre} accede directamente al surtidor.")
        
        # Intentar extraer gasolina del tanque central (Container)
        # Si el tanque no tiene suficiente, el proceso se pausará aquí hasta que el contenedor se llene
        if tanque.level < gas_necesitada:
            print(f"{env.now:7.2f} min: {nombre} está esperando a que haya gasolina suficiente (Disponible: {tanque.level:.1f}L).")
        
        yield tanque.get(gas_necesitada)
        
        # Simular el tiempo físico de cargar gasolina (2 litros por segundo, aprox. 0.5 min total)
        tiempo_carga = gas_necesitada / 80.0  # en minutos
        yield env.timeout(tiempo_carga)
        
        print(f"{env.now:7.2f} min: {nombre} termina de cargar y se retira. Tanque central restante: {tanque.level:.1f}L.")

def generador_vehiculos(env, surtidores, tanque):
    """Genera vehículos que llegan de manera aleatoria."""
    i = 0
    while True:
        # Llega un vehículo cada 4 a 10 minutos
        yield env.timeout(random.uniform(4, 10))
        i += 1
        env.process(vehiculo(env, f"Vehículo {i}", surtidores, tanque))

# Inicialización y ejecución
print("--- INICIANDO SIMULACIÓN DE GASOLINERA ---")
random.seed(SEMILLA)

env = simpy.Environment()

# Contenedor para el combustible
tanque = simpy.Container(env, capacity=CAPACIDAD_TANQUE, init=NIVEL_INICIAL_TANQUE)

# Recurso para los surtidores de servicio
surtidores = simpy.Resource(env, capacity=NUM_SURTIDORES)

# Iniciar procesos controladores
env.process(control_tanque(env, tanque))
env.process(generador_vehiculos(env, surtidores, tanque))

# Correr simulación
env.run(until=TIEMPO_SIMULACION)
print("--- SIMULACIÓN FINALIZADA ---")
print(f"Estado final del tanque central: {tanque.level:.1f} / {tanque.capacity} litros.")
