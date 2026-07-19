# Ejemplo 2: Simulación de Gasolinera (Recursos y Contenedores)

Este ejemplo modela una gasolinera para ilustrar cómo interactúan los recursos con capacidad limitada (los surtidores) y los contenedores de fluidos o inventario continuo (el tanque de gasolina central).

## Planteamiento del Problema

Se desea simular una gasolinera que cuenta con:
* **2 surtidores** de combustible (recursos compartidos).
* **1 tanque central de gasolina** de **1000 litros** de capacidad. Se inicia con **300 litros**.
* Los vehículos llegan de forma aleatoria cada **4 a 10 minutos** de manera uniforme.
* Cada vehículo solicita cargar una cantidad aleatoria de gasolina entre **20 y 50 litros**.
* Si el tanque de combustible desciende a **100 litros** o menos, se genera una llamada automática a una pipa cisterna.
* La pipa cisterna tarda **15 minutos** en llegar y deposita **700 litros** de gasolina al tanque (sin exceder el límite físico de 1000L).
* Si un vehículo accede al surtidor pero no hay suficiente gasolina en el tanque central, debe esperar a que la pipa llegue y llene el tanque antes de poder terminar de cargar.
* La simulación se corre por **2 horas (120 minutos)**.

## Conceptos Clave de SimPy Aplicados

* **`Resource`**: Surtidores de gasolina que restringen cuántos vehículos pueden ser atendidos en paralelo (`capacity = 2`).
* **`Container`**: Representa el tanque central de combustible. Utiliza `.get(litros)` para extraer combustible y `.put(litros)` para reabastecer. Si la solicitud de `.get()` es mayor que el combustible disponible, el proceso se congela automáticamente en espera de que otro proceso haga `.put()`.
* **Proceso de Monitoreo**: Un proceso independiente que revisa las condiciones del contenedor cada minuto e interactúa dinámicamente llamando a otro proceso de recarga.

---

## Código Fuente (`ejemplo_2_gasolinera.py`)

```python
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
```

---

## Salida de la Simulación

Al ejecutar el script anterior, se obtiene la siguiente bitácora de eventos:

```text
--- INICIANDO SIMULACIÓN DE GASOLINERA ---
   7.84 min: Vehículo 1 llega a la gasolinera. Necesita 28L.
   7.84 min: Vehículo 1 accede directamente al surtidor.
   8.19 min: Vehículo 1 termina de cargar y se retira. Tanque central restante: 272.0L.
  11.99 min: Vehículo 2 llega a la gasolinera. Necesita 24L.
  11.99 min: Vehículo 2 accede directamente al surtidor.
  12.29 min: Vehículo 2 termina de cargar y se retira. Tanque central restante: 248.0L.
  17.46 min: Vehículo 3 llega a la gasolinera. Necesita 41L.
  17.46 min: Vehículo 3 accede directamente al surtidor.
  17.97 min: Vehículo 3 termina de cargar y se retira. Tanque central restante: 207.0L.
  25.87 min: Vehículo 4 llega a la gasolinera. Necesita 37L.
  25.87 min: Vehículo 4 accede directamente al surtidor.
  26.34 min: Vehículo 4 termina de cargar y se retira. Tanque central restante: 170.0L.
  34.32 min: Vehículo 5 llega a la gasolinera. Necesita 33L.
  34.32 min: Vehículo 5 accede directamente al surtidor.
  34.73 min: Vehículo 5 termina de cargar y se retira. Tanque central restante: 137.0L.
  38.84 min: Vehículo 6 llega a la gasolinera. Necesita 22L.
  38.84 min: Vehículo 6 accede directamente al surtidor.
  39.12 min: Vehículo 6 termina de cargar y se retira. Tanque central restante: 115.0L.
  43.03 min: Vehículo 7 llega a la gasolinera. Necesita 36L.
  43.03 min: Vehículo 7 accede directamente al surtidor.
  43.48 min: Vehículo 7 termina de cargar y se retira. Tanque central restante: 79.0L.
  44.00 min: ¡ALERTA! El tanque tiene 79.0L. Llamando a la pipa cisterna...
  48.34 min: Vehículo 8 llega a la gasolinera. Necesita 37L.
  48.34 min: Vehículo 8 accede directamente al surtidor.
  48.81 min: Vehículo 8 termina de cargar y se retira. Tanque central restante: 42.0L.
  55.96 min: Vehículo 9 llega a la gasolinera. Necesita 40L.
  55.96 min: Vehículo 9 accede directamente al surtidor.
  56.46 min: Vehículo 9 termina de cargar y se retira. Tanque central restante: 2.0L.
  59.00 min: -> PIPA LLEGA. Se reabastecen 700.0L. Nivel actual del tanque: 702.0L.
  61.15 min: Vehículo 10 llega a la gasolinera. Necesita 33L.
  61.15 min: Vehículo 10 accede directamente al surtidor.
  61.56 min: Vehículo 10 termina de cargar y se retira. Tanque central restante: 669.0L.
  69.36 min: Vehículo 11 llega a la gasolinera. Necesita 38L.
  69.36 min: Vehículo 11 accede directamente al surtidor.
  69.83 min: Vehículo 11 termina de cargar y se retira. Tanque central restante: 631.0L.
  74.68 min: Vehículo 12 llega a la gasolinera. Necesita 47L.
  74.68 min: Vehículo 12 accede directamente al surtidor.
  75.27 min: Vehículo 12 termina de cargar y se retira. Tanque central restante: 584.0L.
  80.35 min: Vehículo 13 llega a la gasolinera. Necesita 45L.
  80.35 min: Vehículo 13 accede directamente al surtidor.
  80.91 min: Vehículo 13 termina de cargar y se retira. Tanque central restante: 539.0L.
  84.39 min: Vehículo 14 llega a la gasolinera. Necesita 33L.
  84.39 min: Vehículo 14 accede directamente al surtidor.
  84.80 min: Vehículo 14 termina de cargar y se retira. Tanque central restante: 506.0L.
  89.34 min: Vehículo 15 llega a la gasolinera. Necesita 24L.
  89.34 min: Vehículo 15 accede directamente al surtidor.
  89.64 min: Vehículo 15 termina de cargar y se retira. Tanque central restante: 482.0L.
  95.39 min: Vehículo 16 llega a la gasolinera. Necesita 44L.
  95.39 min: Vehículo 16 accede directamente al surtidor.
  95.94 min: Vehículo 16 termina de cargar y se retira. Tanque central restante: 438.0L.
 100.68 min: Vehículo 17 llega a la gasolinera. Necesita 22L.
 100.68 min: Vehículo 17 accede directamente al surtidor.
 100.95 min: Vehículo 17 termina de cargar y se retira. Tanque central restante: 416.0L.
 106.70 min: Vehículo 18 llega a la gasolinera. Necesita 31L.
 106.70 min: Vehículo 18 accede directamente al surtidor.
 107.09 min: Vehículo 18 termina de cargar y se retira. Tanque central restante: 385.0L.
 112.98 min: Vehículo 19 llega a la gasolinera. Necesita 39L.
 112.98 min: Vehículo 19 accede directamente al surtidor.
 113.46 min: Vehículo 19 termina de cargar y se retira. Tanque central restante: 346.0L.
--- SIMULACIÓN FINALIZADA ---
Estado final del tanque central: 346.0 / 1000 litros.
```

## Análisis de los Resultados

1. **Gestión del Tanque central (`Container`)**: El tanque central comenzó con 300L y fue descendiendo conforme los vehículos 1 al 7 retiraron gasolina.
2. **Activación de Alerta**: En el minuto 44.0, el proceso `control_tanque` detectó que la gasolina restante del tanque central era de **79.0L** (por debajo del umbral de 100L) y disparó inmediatamente la llamada a la pipa cisterna en segundo plano.
3. **Sincronización Pipa-Vehículos**: Mientras la pipa viajaba (minutos 44 al 59), los vehículos 8 y 9 continuaron llegando y cargando combustible sin problemas ya que el tanque central todavía contenía suficiente combustible (quedando apenas 2.0L en el tanque). Si otro vehículo hubiera solicitado más de 2.0L antes del minuto 59.0, habría quedado bloqueado automáticamente en `yield tanque.get()` hasta la llegada de la pipa cisterna en el minuto 59.0, momento en el cual se reabasteció el tanque a 702.0L y los procesos bloqueados habrían continuado de forma invisible para el programador.
4. **Diseño Eficiente**: El uso combinado de `Resource` (surtidores) y `Container` (tanque) ilustra el poder de SimPy para manejar recursos discretos y continuos de manera concurrente con control dinámico.
