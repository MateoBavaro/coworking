# Sistema de Gestión de Co-Working (UTN - FRLP)

Aplicación web desarrollada en **Python** y **Django** para la administración integral de clientes, espacios de trabajo y reservas de un espacio de co-working. El proyecto aplica arquitectura modular por aplicaciones, validaciones de reglas de negocio en el dominio, baja lógica e integridad referencial, interfaz responsiva con **Bootstrap 5** y pruebas automatizadas.

---

## Características Principales

* **Gestión de Clientes (`clientes`)**
  * Alta y listado de clientes con normalización automática de nombres y validación estricta de formato de DNI (7 a 8 dígitos numéricos) y correo electrónico.
  * Baja lógica (`activo = False`) mediante peticiones `POST` seguras (`{% csrf_token %}`), bloqueando la desactivación si el cliente posee reservas confirmadas pendientes.
  * Filtro dinámico en interfaz para alternar entre clientes activos e historial completo.

* **Gestión de Espacios (`espacios`)**
  * Visualización en tarjetas de salas de reuniones, oficinas privadas y escritorios individuales con capacidad y tarifa por hora.
  * Validación de invariantes de negocio (capacidad mayor a cero, precios positivos, nombres válidos).
  * Baja lógica (`disponible = False`) protegida contra dependencias activas y filtro de visualización.

* **Gestión de Reservas (`reservas`)**
  * Creación de reservas filtrando únicamente clientes activos y espacios disponibles.
  * Prevención de solapamiento de horarios (`fecha_inicio` / `fecha_fin`) para un mismo espacio con reservas confirmadas.
  * Cálculo automático de duración en horas (`duracion_horas`) y costo total (`costo_total`) según la tarifa horaria del espacio.
  * Cancelación de reservas por `POST` sin pérdida de historial.

* **Pruebas Automatizadas**
  * Suite de **20 tests unitarios y de integración** (`django.test.TestCase`) cubriendo casos válidos, rechazos por reglas de negocio, normalización, baja lógica y detección de superposición horaria.

---

## Tecnologías Utilizadas

* **Backend:** Python 3, Django 6
* **Frontend:** HTML5, CSS3, Bootstrap 5, Django Templates
* **Base de Datos:** SQLite (entorno de desarrollo y pruebas) / compatible con SQL Server
* **Control de Versiones:** Git & GitHub

---

## Estructura del Proyecto

```text
coworking/
├── config/             # Configuración global del proyecto (settings, urls, wsgi)
├── clientes/           # App de gestión y validación de clientes
├── espacios/           # App de administración de salas y puestos de trabajo
├── reservas/           # App de reservas, control de horarios y cálculo de tarifas
├── templates/          # Plantilla base (base.html) con navegación y alertas
├── manage.py
└── requirements.txt

---

## Instalación y Ejecución Local

1. **Clonar el repositorio:**

        git clone [https://github.com/MateoBavaro/coworking.git](https://github.com/MateoBavaro/coworking.git)
        cd coworking

2. **Crear y activar el entorno virtual:**

        python -m venv venv
        .\venv\Scripts\Activate.ps1

3. **Instalar dependencias:**

        pip install -r requirements.txt

4. **Aplicar migraciones y crear usuario administrador:**

        python manage.py migrate
        python manage.py createsuperuser

5. **Ejecutar la suite de pruebas automatizadas:**

        python manage.py test

6. **Iniciar el servidor de desarrollo:**

        python manage.py runserver

   Acceder desde el navegador a `[http://127.0.0.1:8000/](http://127.0.0.1:8000/)`.

---

## Autor

* **Mateo Bavaro** — Tecnicatura Universitaria en Programación (UTN - FRLP)