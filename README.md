# Sistema de Gestión de Co-Working (UTN - FRLP)

Aplicación web desarrollada en **Python** y **Django** para la administración integral de clientes, espacios de trabajo y reservas de un espacio de co-working. El proyecto aplica arquitectura modular por aplicaciones, validaciones de reglas de negocio en el dominio, baja lógica e integridad referencial, interfaz responsiva con **Bootstrap 5.3** y pruebas automatizadas.

---

## Características Principales

- **Gestión de Clientes (`clientes`)**
  - Alta y listado de clientes con normalización de datos y validación estricta de formato de DNI (7 a 8 dígitos numéricos) y correo electrónico.
  - Baja lógica (`activo = False`) mediante peticiones `POST` seguras (`{% csrf_token %}`), bloqueando la desactivación si el cliente posee reservas confirmadas pendientes.
  - Filtro dinámico en interfaz para alternar entre clientes activos e historial completo.

- **Gestión de Espacios (`espacios`)**
  - Visualización en tarjetas de salas de reuniones, oficinas privadas y escritorios individuales con capacidad y tarifa por hora.
  - Validación de invariantes de negocio (capacidad mayor a cero, precios positivos, nombres válidos).
  - Baja lógica (`disponible = False`) protegida contra dependencias activas y filtro de visualización.

- **Gestión de Reservas, Estadísticas y Notificaciones (`reservas`)**
  - Creación de reservas filtrando únicamente clientes activos y espacios disponibles.
  - Validación de fechas (sin fechas pasadas ni hora de fin anterior o igual al inicio) y prevención de solapamiento de horarios (`fecha_inicio` / `fecha_fin`) en reservas activas del mismo espacio.
  - Cálculo automático de duración en horas (`duracion_horas`) y costo total (`costo_total`) según la tarifa horaria del espacio.
  - Actualización automática de reservas vencidas a estado completada (`actualizar_finalizadas()`) y cancelación por `POST` sin pérdida de historial.
  - Envío de correos de confirmación y cancelación en formato **HTML** mediante `EmailMultiAlternatives` (con alternativa en texto plano).
  - Panel de **Estadísticas** (`/reservas/dashboard/`) accesible desde la barra superior con cálculo de ingresos reales, conteo de reservas por estado, rendimiento por espacio y exportación de reportes en **CSV** (`/reservas/dashboard/exportar-csv/`).

- **Pruebas Automatizadas**
  - Suite de pruebas unitarias (`django.test.TestCase`) cubriendo reglas de negocio del modelo, cálculo de duración y costos, baja lógica y reutilización de horarios, actualización de reservas finalizadas, validación de formularios, envío de correos y exportación CSV.

---

## Tecnologías Utilizadas

- **Backend:** Python 3, Django 6
- **Frontend:** HTML5, CSS3, Bootstrap 5.3, Django Templates
- **Base de Datos:** SQLite (entorno de desarrollo y pruebas) / compatible con SQL Server
- **Control de Versiones:** Git & GitHub

---

## Estructura del Proyecto

```text
coworking/
├── config/             # Configuración global del proyecto (settings, urls, wsgi)
├── clientes/           # App de gestión y validación de clientes
├── espacios/           # App de administración de salas y puestos de trabajo
├── reservas/           # App de reservas, estadísticas, exportación CSV, correos y tests
├── templates/          # Plantilla base (base.html) con navegación y alertas
├── manage.py
└── requirements.txt
```

---

## Instalación y Ejecución Local

1. **Clonar el repositorio:**

   ```bash
   git clone https://github.com/MateoBavaro/coworking.git
   cd coworking
   ```

2. **Crear y activar el entorno virtual:**

   ```powershell
   python -m venv venv
   .\venv\Scripts\Activate.ps1
   ```

3. **Instalar dependencias:**

   ```powershell
   pip install -r requirements.txt
   ```

4. **Configurar variables de entorno:**

   Creá un archivo `.env` en la raíz del proyecto (verificá que figure en `.gitignore` antes de hacer commit) con tus variables de configuración (`SECRET_KEY`, `DEBUG` y los parámetros de correo `EMAIL_HOST`, `EMAIL_PORT`, `EMAIL_HOST_USER`, `EMAIL_HOST_PASSWORD`, `EMAIL_USE_TLS`, `DEFAULT_FROM_EMAIL`).

5. **Aplicar migraciones y crear usuario administrador:**

   ```powershell
   python manage.py migrate
   python manage.py createsuperuser
   ```

6. **Ejecutar la suite de pruebas automatizadas:**

   ```powershell
   python manage.py test
   ```

7. **Iniciar el servidor de desarrollo:**

   ```powershell
   python manage.py runserver
   ```

   Acceder desde el navegador a `http://127.0.0.1:8000/`.

---

## Autor

- **Mateo Bavaro** — Tecnicatura Universitaria en Programación (UTN - FRLP)