# Ejemplo 1: Simulación de Fila en un Banco

Este ejemplo simula el flujo clásico de clientes que llegan a una sucursal bancaria para realizar un trámite en ventanilla. La sucursal cuenta con un número limitado de cajeros.

## Planteamiento del Problema

Se desea modelar una sucursal bancaria con las siguientes características:
* Los clientes llegan de forma aleatoria siguiendo un proceso de Poisson con un tiempo promedio entre llegadas de **3 minutos**.
* El banco tiene **2 cajeros** que atienden a los clientes.
* El tiempo de servicio por cliente varía de forma exponencial con una media de **5 minutos**.
* Si todos los cajeros están ocupados, los clientes deben esperar en una única cola común hasta que se desocupe un cajero (disciplina FIFO).
* Se quiere analizar el tiempo de espera promedio de los clientes durante **1 hora (60 minutos)** de operación.

## Conceptos Clave de SimPy Aplicados

* **`Environment`**: Gestiona el tiempo y los eventos de la simulación.
* **`Resource`**: Los cajeros representan un recurso con capacidad finita (`capacity = 2`).
* **`Process`**:
  * `generador_clientes`: Genera llegadas periódicas e independientes utilizando retardos de tiempo (`env.timeout(intervalo)`).
  * `cliente`: Representa la secuencia de acciones de cada cliente (llegada, solicitud de cajero, espera, atención y salida).

---

## Código Fuente (`ejemplo_1_banco.py`)

A continuación se muestra el código en Python:

```python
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
```

---

## Salida de la Simulación

Al ejecutar el script anterior, se obtiene la siguiente bitácora de eventos y estadísticas:

```text
--- INICIANDO SIMULACIÓN DE FILA EN EL BANCO ---
   3.06 min: Cliente 1 llega al banco.
   3.06 min: Cliente 1 es atendido después de esperar  0.00 min.
   3.14 min: Cliente 2 llega al banco.
   3.14 min: Cliente 2 es atendido después de esperar  0.00 min.
   3.89 min: Cliente 3 llega al banco.
   4.67 min: Cliente 1 termina su trámite y sale del banco.
   4.67 min: Cliente 3 es atendido después de esperar  0.77 min.
   7.28 min: Cliente 4 llega al banco.
   7.55 min: Cliente 5 llega al banco.
   9.20 min: Cliente 6 llega al banco.
   9.29 min: Cliente 7 llega al banco.
   9.80 min: Cliente 2 termina su trámite y sale del banco.
   9.80 min: Cliente 4 es atendido después de esperar  2.52 min.
  10.03 min: Cliente 8 llega al banco.
  10.11 min: Cliente 9 llega al banco.
  10.78 min: Cliente 10 llega al banco.
  13.32 min: Cliente 4 termina su trámite y sale del banco.
  13.32 min: Cliente 5 es atendido después de esperar  5.77 min.
  13.92 min: Cliente 11 llega al banco.
  14.67 min: Cliente 12 llega al banco.
  15.80 min: Cliente 3 termina su trámite y sale del banco.
  15.80 min: Cliente 6 es atendido después de esperar  6.61 min.
  17.26 min: Cliente 5 termina su trámite y sale del banco.
  17.26 min: Cliente 7 es atendido después de esperar  7.97 min.
  17.29 min: Cliente 7 termina su trámite y sale del banco.
  17.29 min: Cliente 8 es atendido después de esperar  7.26 min.
  17.34 min: Cliente 13 llega al banco.
  20.93 min: Cliente 14 llega al banco.
  22.18 min: Cliente 15 llega al banco.
  22.69 min: Cliente 16 llega al banco.
  24.09 min: Cliente 6 termina su trámite y sale del banco.
  24.09 min: Cliente 9 es atendido después de esperar 13.98 min.
  25.49 min: Cliente 8 termina su trámite y sale del banco.
  25.49 min: Cliente 10 es atendido después de esperar 14.71 min.
  25.97 min: Cliente 10 termina su trámite y sale del banco.
  25.97 min: Cliente 11 es atendido después de esperar 12.05 min.
  26.15 min: Cliente 9 termina su trámite y sale del banco.
  26.15 min: Cliente 12 es atendido después de esperar 11.47 min.
  26.48 min: Cliente 11 termina su trámite y sale del banco.
  26.48 min: Cliente 13 es atendido después de esperar  9.14 min.
  31.11 min: Cliente 13 termina su trámite y sale del banco.
  31.11 min: Cliente 14 es atendido después de esperar 10.18 min.
  32.14 min: Cliente 17 llega al banco.
  35.55 min: Cliente 12 termina su trámite y sale del banco.
  35.55 min: Cliente 15 es atendido después de esperar 13.37 min.
  36.07 min: Cliente 18 llega al banco.
  39.34 min: Cliente 14 termina su trámite y sale del banco.
  39.34 min: Cliente 16 es atendido después de esperar 16.65 min.
  39.39 min: Cliente 15 termina su trámite y sale del banco.
  39.39 min: Cliente 17 es atendido después de esperar  7.25 min.
  41.72 min: Cliente 16 termina su trámite y sale del banco.
  41.72 min: Cliente 18 es atendido después de esperar  5.65 min.
  43.41 min: Cliente 17 termina su trámite y sale del banco.
  46.92 min: Cliente 19 llega al banco.
  46.92 min: Cliente 19 es atendido después de esperar  0.00 min.
  49.81 min: Cliente 20 llega al banco.
  50.56 min: Cliente 18 termina su trámite y sale del banco.
  50.56 min: Cliente 20 es atendido después de esperar  0.75 min.
  52.39 min: Cliente 21 llega al banco.
  52.53 min: Cliente 22 llega al banco.
  53.31 min: Cliente 23 llega al banco.
  54.33 min: Cliente 24 llega al banco.
  54.58 min: Cliente 25 llega al banco.
  55.38 min: Cliente 26 llega al banco.
  55.70 min: Cliente 27 llega al banco.
  56.66 min: Cliente 20 termina su trámite y sale del banco.
  56.66 min: Cliente 21 es atendido después de esperar  4.27 min.
  56.67 min: Cliente 28 llega al banco.
  56.81 min: Cliente 19 termina su trámite y sale del banco.
  56.81 min: Cliente 22 es atendido después de esperar  4.28 min.
  58.04 min: Cliente 29 llega al banco.
  58.74 min: Cliente 30 llega al banco.
  59.12 min: Cliente 22 termina su trámite y sale del banco.
  59.12 min: Cliente 23 es atendido después de esperar  5.81 min.
  59.67 min: Cliente 31 llega al banco.

--- ESTADÍSTICAS ---
Total de clientes que llegaron a ser atendidos: 23
Tiempo de espera promedio en fila: 6.98 minutos
Tiempo de espera máximo registrado: 16.65 minutos
```

## Análisis de los Resultados

Con base en la simulación:
1. **Capacidad del Sistema**: A pesar de que los clientes llegan en promedio cada 3 minutos y hay 2 cajeros (lo cual sugiere una capacidad teórica de atender 1 cliente cada 1.5 minutos en promedio), la variabilidad estocástica en los tiempos de llegada y de atención genera un efecto de cuello de botella.
2. **Tiempos de Espera**: El tiempo de espera promedio en fila fue de **6.98 minutos**. El tiempo de espera máximo registrado para un cliente fue de **16.65 minutos** (Cliente 16), lo que indica momentos de alta saturación.
3. **Utilidad Académica**: Este modelo base puede expandirse fácilmente aumentando el número de cajeros (`NUM_CAJEROS`) para ver cómo disminuyen los tiempos de espera, lo que es un clásico ejercicio en la teoría de colas de espera.
