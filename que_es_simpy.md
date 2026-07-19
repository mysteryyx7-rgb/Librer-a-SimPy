# ¿Qué es la librería SimPy?

**SimPy** (Simulation in Python) es un framework de **simulación de eventos discretos (DES - Discrete Event Simulation)** basado en procesos para Python. Permite modelar sistemas del mundo real donde los cambios ocurren en momentos específicos en el tiempo (eventos) en lugar de transcurrir de manera continua.

Es ampliamente utilizado en ingeniería industrial, investigación de operaciones, telecomunicaciones y desarrollo de software para analizar el rendimiento de sistemas complejos, como colas de espera, cadenas de suministro, redes de computadoras y procesos de manufactura.

---

## 1. Fundamentos de la Simulación de Eventos Discretos (DES)

En la simulación de eventos discretos, el estado del sistema cambia solo cuando ocurre un **evento**. 

* **El tiempo es discreto (saltos de tiempo):** A diferencia de las simulaciones continuas (que resuelven ecuaciones diferenciales paso a paso en el tiempo), en una simulación de eventos discretos el reloj de simulación salta directamente del tiempo del evento actual al tiempo del siguiente evento programado.
* **Componentes Pasivos vs. Activos:** Los componentes activos (procesos) realizan acciones y compiten por componentes pasivos (recursos o contenedores).

---

## 2. Conceptos Clave en SimPy

SimPy se estructura en torno a unos pocos conceptos fundamentales pero extremadamente potentes:

### A. El Entorno de Simulación (`Environment`)
El `Environment` (entorno) es el núcleo de cualquier simulación de SimPy. Se encarga de:
* Mantener el **reloj de simulación** (`env.now`).
* Administrar la **cola de eventos** y programarlos en orden cronológico.
* Ejecutar la simulación a través de `env.run()`.

### B. Procesos (`Processes`)
Los procesos representan el comportamiento activo del sistema (por ejemplo, clientes, autos, mensajes, máquinas).
* Se definen como **funciones generadoras** de Python (`def` con sentencias `yield`).
* Se registran en el entorno usando `env.process(mi_proceso())`.
* La sentencia `yield` le dice a SimPy: *"Suspende este proceso hasta que ocurra el evento que estoy esperando"*.

### C. Eventos (`Events`)
Son notificaciones de que algo ha ocurrido o va a ocurrir. Los procesos interactúan a través de ellos.
* `env.timeout(delay)`: Es el evento más común. Representa el paso del tiempo (por ejemplo, el tiempo que tarda un cliente en ser atendido o el trayecto de un vehículo).
* Eventos de solicitud y liberación de recursos.

### D. Recursos (`Resources`)
Los recursos son elementos del sistema con capacidad limitada que los procesos pueden solicitar y liberar. SimPy ofrece tres tipos principales de recursos:

1. **`Resource` (Recurso Estándar):**
   * Funciona bajo un esquema de "primer llegado, primer servido" (FIFO) por defecto.
   * Varios procesos pueden solicitar el recurso, pero solo un número limitado (`capacity`) puede usarlo simultáneamente. Los demás esperan en una cola.
   * *Ejemplo:* Cajeros automáticos, servidores web, cajas de supermercado.

2. **`PriorityResource` (Recurso con Prioridad):**
   * Permite que los procesos solicitantes tengan una prioridad. Los procesos con mayor prioridad (menor valor numérico) se atienden primero.
   * *Ejemplo:* Sala de emergencias de un hospital (pacientes graves primero).

3. **`PreemptiveResource` (Recurso con Interrupción):**
   * Permite que un proceso con mayor prioridad interrumpa (desaloje) a un proceso con menor prioridad que esté usando el recurso en ese momento.
   * *Ejemplo:* Procesador CPU ejecutando una tarea del sistema de alta prioridad sobre una tarea de usuario.

### E. Contenedores (`Containers`)
Modelan recursos continuos o de tipo "granel" (líquidos, energía, inventario no diferenciado).
* Tienen una capacidad física máxima.
* Los procesos pueden verter elementos en el contenedor usando `.put(cantidad)` o extraerlos usando `.get(cantidad)`.
* Si un contenedor se llena, los procesos que intentan hacer `.put()` se bloquean hasta que haya espacio. Si se vacía, los procesos que hacen `.get()` esperan a que se reabastezca.
* *Ejemplo:* El tanque de combustible de una gasolinera, almacenamiento de agua.

### F. Tiendas (`Stores`)
Modelan inventarios de objetos discretos y diferenciados.
* A diferencia de los `Containers` que solo manejan cantidades numéricas continuas, las `Stores` almacenan objetos de Python reales.
* Los procesos pueden colocar objetos usando `.put(item)` y tomarlos usando `.get()`.
* *Ejemplo:* Una cola de producción donde se producen y consumen piezas específicas con atributos propios.

---

## 3. ¿Cómo funciona el flujo de control?

El flujo de control de SimPy utiliza generadores (`yield`). Cuando un proceso hace `yield`:
1. El control regresa al `Environment`.
2. El proceso se congela en su estado actual.
3. El `Environment` procesa otros eventos y avanza el reloj de la simulación.
4. Cuando el evento esperado se resuelve, el proceso se reanuda desde donde se quedó.

Este diseño permite escribir código de simulación altamente legible, asíncrono y concurrente de forma muy natural en Python estándar.
