# StockSync: Verificador de Stock Distribuido

Sistema de gestión y verificación de inventario altamente disponible, utilizando una arquitectura basada en contenedores para procesar consultas y actualizaciones de stock en tiempo real.

## Integrantes del Equipo
* Ricardo Antonio Sabido Gonzalez
* Ramirez Mora Carolina
* Leon Perez Aaron Rodrigo

## Arquitectura del Sistema (Docker Compose)
El proyecto implementa el patrón de microservicios con tres contenedores aislados:
1. **Nginx:** Proxy inverso y enrutador (Puerto 8000).
2. **Flask (uWSGI):** API RESTful y lógica de negocio (Puerto 8080).
3. **MySQL:** Base de datos relacional para persistencia.

## Casos de Uso Implementados
* Visualización de inventario en tiempo real.
* Actualización individual de existencias.
* Alta de nuevos productos.
* Búsqueda y filtrado específico.
* Ingesta masiva de datos (archivos JSON).
* Auditoría y trazabilidad con detección de anomalías.

## Instrucciones de Despliegue
Para levantar el sistema localmente:
```bash
docker-compose build --no-cache
docker-compose up