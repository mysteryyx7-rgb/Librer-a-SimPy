# Documentación e Investigación de la Librería SimPy

Este repositorio contiene una guía conceptual detallada y ejemplos prácticos sobre **SimPy**, un framework de simulación de eventos discretos basado en procesos para el lenguaje de programación Python.

El objetivo de este proyecto es proporcionar una documentación clara y reproducible que abarque desde los conceptos fundamentales hasta implementaciones realistas de sistemas de colas y flujos secuenciales de recursos.

---

## Estructura del Repositorio

El repositorio se compone de los siguientes archivos de documentación en formato Markdown, organizados de forma progresiva:

1. **[¿Qué es la librería SimPy?](que_es_simpy.md)**
   * Explica los fundamentos de la Simulación de Eventos Discretos (DES).
   * Detalla los componentes principales de SimPy: `Environment`, `Processes`, `Events`, `Resources` (y sus variantes), `Containers` y `Stores`.
   * Describe el funcionamiento del flujo de control asíncrono basado en generadores (`yield`).

2. **[Ejemplo 1: Simulación de Fila en un Banco](ejemplo_1_banco.md)**
   * **Concepto:** Colas de espera básicas y recursos estándar (`Resource`).
   * **Descripción:** Clientes que llegan de manera aleatoria a una ventanilla única/múltiple con tiempos de atención estocásticos (distribución exponencial). Incluye cálculo de tiempo de espera promedio y tiempo de espera máximo.

3. **[Ejemplo 2: Simulación de Gasolinera](ejemplo_2_gasolinera.md)**
   * **Concepto:** Recursos limitados y depósitos de inventario continuo (`Container`).
   * **Descripción:** Vehículos que cargan combustible de un tanque central y un sistema de alerta automatizado que llama a una pipa cisterna de reabastecimiento en segundo plano cuando la gasolina baja de un nivel crítico.

4. **[Ejemplo 3: Simulación de Taller Mecánico](ejemplo_3_taller_mecanico.md)**
   * **Concepto:** Sistemas de colas secuenciales o en serie (flujos multitarea).
   * **Descripción:** Vehículos que transitan de manera obligatoria por tres fases consecutivas del taller: Diagnóstico, Reparación y Lavado. Cada fase cuenta con recursos propios y capacidades limitadas.

---

## Cómo Ejecutar los Ejemplos de Simulación

Todos los ejemplos prácticos cuentan con un script ejecutable escrito en Python estándar utilizando la librería `simpy`.

### Requisitos Previos

Asegúrate de tener Python 3 instalado. Puedes verificar tu versión con:
```bash
python --version
```

### 1. Instalación de SimPy

Para poder correr los códigos de simulación, instala la librería a través de `pip`:
```bash
pip install simpy
```

### 2. Ejecutar los scripts

Los archivos Python correspondientes a cada ejemplo están ubicados en la raíz del repositorio. Para ejecutarlos y ver las bitácoras en tiempo real, corre los siguientes comandos desde tu terminal:

* **Para la simulación del Banco:**
  ```bash
  python ejemplo_1_banco.py
  ```
* **Para la simulación de la Gasolinera:**
  ```bash
  python ejemplo_2_gasolinera.py
  ```
* **Para la simulación del Taller Mecánico:**
  ```bash
  python ejemplo_3_taller_mecanico.py
  ```

*Nota: Todos los scripts están configurados con una semilla aleatoria fija (`random.seed(42)`) para garantizar la reproductibilidad exacta de los resultados mostrados en la documentación.*
