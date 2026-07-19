# Ejemplo 3: Simulación de Taller Mecánico (Colas Secuenciales)

Este ejemplo modela un taller de servicio automotriz con múltiples fases secuenciales. Ilustra cómo diseñar sistemas complejos de líneas de producción donde un proceso fluye a través de múltiples recursos en cadena.

## Planteamiento del Problema

Se desea modelar un taller mecánico que procesa autos de la siguiente manera:
1. **Llegada**: Los autos llegan al taller de forma aleatoria con un tiempo promedio de **12 minutos** (distribución exponencial).
2. **Fase 1 (Diagnóstico)**: Cada auto debe ser diagnosticado primero. Hay **1 puesto de diagnóstico** disponible (Resource, `capacity = 1`). El tiempo de diagnóstico varía de forma uniforme entre **5 y 10 minutos**.
3. **Fase 2 (Reparación)**: Una vez diagnosticado, el auto pasa a la zona de reparación. Hay **2 mecánicos** trabajando (Resource, `capacity = 2`). El tiempo de reparación promedio es de **20 minutos** (distribución exponencial).
4. **Fase 3 (Lavado)**: Tras ser reparado, el auto pasa a un puesto de lavado. Hay **1 puesto de lavado** (Resource, `capacity = 1`). El tiempo de lavado varía de forma uniforme entre **8 y 12 minutos**.
5. **Salida**: Tras el lavado, el auto se entrega al cliente y sale del sistema taller.

Se quiere simular el taller durante **2 horas (120 minutos)** y recolectar las siguientes estadísticas:
* Total de autos atendidos por completo.
* Tiempo total promedio de estancia en el taller.
* Tiempo de espera promedio de fila en cada una de las 3 fases.

## Conceptos Clave de SimPy Aplicados

* **Flujo Secuencial**: Demuestra el encadenamiento de recursos. El proceso del vehículo solicita un recurso, lo libera tras usarlo, solicita el siguiente recurso de la cadena, y así sucesivamente.
* **Múltiples Recursos Independientes**: Se utiliza un diccionario o estructura de recursos distintos asociados al mismo entorno (`env`).
* **Variables de Estado y Estadísticas**: Almacenamiento de marcas de tiempo (`env.now`) en variables locales al proceso para calcular tiempos de ciclo parciales y globales de manera precisa.

---

## Código Fuente (`ejemplo_3_taller_mecanico.py`)

```python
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
```

---

## Salida de la Simulación

Al ejecutar el script anterior, se obtiene la siguiente bitácora de eventos y estadísticas:

```text
--- INICIANDO SIMULACIÓN DE TALLER MECÁNICO ---
  12.24 min: Auto 1 llega al taller.
  12.24 min: Auto 1 inicia diagnóstico directo.
  12.54 min: Auto 2 llega al taller.
  15.58 min: Auto 3 llega al taller.
  18.62 min: Auto 1 termina diagnóstico.
  18.62 min: Auto 1 inicia reparación directa.
  18.62 min: Auto 2 inicia diagnóstico tras esperar  6.07 min.
  28.08 min: Auto 2 termina diagnóstico.
  28.08 min: Auto 2 inicia reparación directa.
  28.08 min: Auto 3 inicia diagnóstico tras esperar 12.50 min.
  29.90 min: Auto 2 termina reparación.
  29.90 min: Auto 2 inicia lavado directo.
  31.58 min: Auto 4 llega al taller.
  34.54 min: Auto 5 llega al taller.
  35.19 min: Auto 3 termina diagnóstico.
  35.19 min: Auto 3 inicia reparación directa.
  35.19 min: Auto 4 inicia diagnóstico tras esperar  3.61 min.
  35.72 min: Auto 3 termina reparación.
  38.02 min: Auto 2 termina lavado y sale del taller.
  38.02 min: Auto 3 inicia lavado tras esperar  2.29 min.
  41.18 min: Auto 4 termina diagnóstico.
  41.18 min: Auto 4 inicia reparación directa.
  41.18 min: Auto 5 inicia diagnóstico tras esperar  6.64 min.
  41.20 min: Auto 1 termina reparación.
  42.99 min: Auto 6 llega al taller.
  47.28 min: Auto 5 termina diagnóstico.
  47.28 min: Auto 5 inicia reparación directa.
  47.28 min: Auto 6 inicia diagnóstico tras esperar  4.30 min.
  48.61 min: Auto 3 termina lavado y sale del taller.
  48.61 min: Auto 1 inicia lavado tras esperar  7.42 min.
  52.32 min: Auto 6 termina diagnóstico.
  53.66 min: Auto 7 llega al taller.
  53.66 min: Auto 7 inicia diagnóstico directo.
  56.93 min: Auto 4 termina reparación.
  56.93 min: Auto 6 inicia reparación tras esperar  4.61 min.
  59.84 min: Auto 1 termina lavado y sale del taller.
  59.84 min: Auto 4 inicia lavado tras esperar  2.91 min.
  60.31 min: Auto 6 termina reparación.
  60.37 min: Auto 7 termina diagnóstico.
  60.37 min: Auto 7 inicia reparación directa.
  68.04 min: Auto 8 llega al taller.
  68.04 min: Auto 8 inicia diagnóstico directo.
  68.57 min: Auto 7 termina reparación.
  69.21 min: Auto 9 llega al taller.
  71.67 min: Auto 4 termina lavado y sale del taller.
  71.67 min: Auto 6 inicia lavado tras esperar 11.36 min.
  73.52 min: Auto 8 termina diagnóstico.
  73.52 min: Auto 8 inicia reparación directa.
  73.52 min: Auto 9 inicia diagnóstico tras esperar  4.32 min.
  80.44 min: Auto 5 termina reparación.
  82.08 min: Auto 6 termina lavado y sale del taller.
  82.08 min: Auto 7 inicia lavado tras esperar 13.51 min.
  82.17 min: Auto 9 termina diagnóstico.
  82.17 min: Auto 9 inicia reparación directa.
  91.77 min: Auto 10 llega al taller.
  91.77 min: Auto 10 inicia diagnóstico directo.
  92.23 min: Auto 7 termina lavado y sale del taller.
  92.23 min: Auto 5 inicia lavado tras esperar 11.79 min.
  97.48 min: Auto 11 llega al taller.
  99.53 min: Auto 10 termina diagnóstico.
  99.53 min: Auto 11 inicia diagnóstico tras esperar  2.05 min.
 103.54 min: Auto 5 termina lavado y sale del taller.
 106.44 min: Auto 8 termina reparación.
 106.44 min: Auto 8 inicia lavado directo.
 106.44 min: Auto 10 inicia reparación tras esperar  6.90 min.
 108.84 min: Auto 11 termina diagnóstico.
 109.04 min: Auto 12 llega al taller.
 109.04 min: Auto 12 inicia diagnóstico directo.
 109.61 min: Auto 13 llega al taller.
 113.71 min: Auto 14 llega al taller.
 114.70 min: Auto 15 llega al taller.
 115.18 min: Auto 12 termina diagnóstico.
 115.18 min: Auto 13 inicia diagnóstico tras esperar  5.58 min.
 116.75 min: Auto 8 termina lavado y sale del taller.
 117.88 min: Auto 16 llega al taller.

--- ESTADÍSTICAS DEL TALLER ---
Total de autos que completaron el proceso: 8
Tiempo total promedio en el taller: 42.70 minutos
Espera promedio en Diagnóstico: 3.47 minutos
Espera promedio en Reparación: 1.15 minutos
Espera promedio en Lavado: 6.16 minutos
```

## Análisis de los Resultados

1. **Cuellos de Botella Secuenciales**: A pesar de que la etapa de reparación tiene 2 mecánicos, el mayor tiempo de espera promedio se da en la estación de **Lavado (6.16 minutos)**, seguido de **Diagnóstico (3.47 minutos)**. Esto nos indica que el puesto de lavado único actúa como el principal cuello de botella al final del flujo.
2. **Eficiencia Global**: Un auto tarda en promedio **42.70 minutos** en completar todo el proceso dentro del taller. Esto incluye los tiempos de servicio sumados más las esperas en las tres filas.
3. **Modelado en SimPy**: Este ejemplo demuestra cómo los procesos de SimPy pueden fluir de un recurso a otro de forma limpia y transparente usando sentencias `with recurso.request() as req: yield req`. Al utilizar el bloque `with`, SimPy se asegura de liberar el recurso automáticamente cuando termina la indentación, evitando bloqueos y fugas de recursos indeseadas.
