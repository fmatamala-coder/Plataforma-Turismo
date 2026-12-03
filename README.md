# Plataforma de Experiencias Turísticas

Aplicación web desarrollada en **Django** para la gestión, publicación y reserva de experiencias turísticas en Chile. Integra pronóstico meteorológico en tiempo real desde la API externa de **Open-Meteo** para actividades dentro de los próximos 14 días y expone una **API REST** pública de solo lectura mediante **Django REST Framework**.


**Realizado por Rhonny Duarte y Francisca Matamala**

Estudiantes de Ingeniería en Informática

---

## Requisitos Previos

* **Python** 3.10 o superior
* **Visual Studio Code** (opcional, recomendado para desarrollo)
* **pip** (gestor de paquetes de Python)
* Conexión a internet (para consultar el pronóstico meteorológico desde `https://open-meteo.com`)

---

## 1. Instalación y Configuración

1. **Clonar o descargar el repositorio** y ubicarse en la carpeta raíz del proyecto, luego ingresar a la carpeta **`turismo`** (donde se encuentra `manage.py`):
   ```bash
   cd nombre-del-repositorio/turismo
   ```

2. **Crear y activar un entorno virtual:**
   * **En Windows (PowerShell / CMD):**
     ```bash
     python -m venv [nombre_entorno]
     [nombre_entorno]\Scripts\activate
     ```
     *(Reemplaza `[nombre_entorno]` por el nombre de tu entorno virtual, por ejemplo `venv`).*

   * **En Linux / macOS:**
     ```bash
     python3 -m venv [nombre_entorno]
     source [nombre_entorno]/bin/activate
     ```

3. **Configurar el intérprete en Visual Studio Code (si usas VS Code):**
   * Abre la paleta de comandos (**Command Palette**: `Ctrl + Shift + P`).
   * Busca y selecciona: **`Python: Select Interpreter`**.
   * Haz clic en **`Enter interpreter path...`** -> **`Find...`**.
   * Entra a la carpeta de tu entorno virtual (`[nombre_entorno]`), abre la carpeta **`Scripts`** y selecciona el archivo **`python.exe`**.

4. **Instalar las dependencias:**
   Con el entorno virtual activado, ejecuta:
   ```bash
   pip install django requests djangorestframework
   pip install -r requirements.txt
   ```

5. **Aplicar las migraciones de la base de datos:**
   ```bash
   python manage.py migrate
   ```

6. **Crear un superusuario (Administrador):**
   ```bash
   python manage.py createsuperuser
   ```
   Sigue las instrucciones en pantalla para definir nombre de usuario, correo y contraseña.

---

## 2. Ejecución del Proyecto

1. **Asegúrate de estar dentro de la carpeta `turismo` con el entorno virtual activado e inicia el servidor:**
   ```bash
   python manage.py runserver
   ```

2. **Acceder a las distintas secciones en el navegador:**
   * **Catálogo público:** `http://localhost:8000/`
   * **Panel de administración (Django Admin):** `http://localhost:8000/admin/`
   * **API REST (Listado de experiencias):** `http://localhost:8000/api/experiencias/`

---

## 3. Procedimiento para Preparar Datos de Demostración

Para verificar todas las funcionalidades del sistema (catálogo, filtros, pronóstico meteorológico de 14 días, reservas y API REST), sigue estos pasos desde **Django Admin** (`http://localhost:8000/admin/`):

### Paso A: Crear Categorías
En la sección **Categorías**, agrega al menos dos categorías de ejemplo:
* `Aventura` (Ej. Actividades al aire libre y deportes)
* `Gastronomía y Cultura` (Ej. Tours culturales y degustaciones)

### Paso B: Crear Usuarios de Prueba
En la sección **Usuarios**, crea un usuario cliente (sin permisos de staff/superusuario) para probar el flujo de reservas y cancelaciones desde la interfaz pública.

### Paso C: Crear Experiencias Turísticas (Casos de Prueba)
En la sección **Experiencias**, crea los siguientes registros para demostrar todas las reglas de negocio:

1. **Experiencia 1 — Dentro de los próximos 14 días (Con pronóstico y disponible para reserva):**
   * **Nombre:** `Trekking Cerro La Campana`
   * **Descripción:** `Ascenso guiado por senderos nativos con vista panorámica del valle.`
   * **Ubicación:** `Olmué`
   * **Latitud:** `-32.953600`
   * **Longitud:** `-71.119700`
   * **URL de la imagen:** `https://unsplash.com`
   * **Fecha:** Seleccionar una fecha entre **mañana y 10 días más** (ej. a las `09:00`).
   * **Duración (minutos):** `360`
   * **Precio por persona:** `25000`
   * **Capacidad máxima:** `10`
   * **Publicada:** Marcado (`True`)
   * *Resultado esperado:* Aparece en la sección destacada de próximos 14 días, muestra temperatura mínima, máxima y condición climática con emoji, y permite realizar reservas.

2. **Experiencia 2 — Fuera de los próximos 14 días (Sin pronóstico):**
   * **Nombre:** `Tour Astronómico Valle del Elqui`
   * **Descripción:** `Observación nocturna de estrellas y constelaciones con telescopios profesionales.`
   * **Ubicación:** `Vicuña`
   * **Latitud:** `-30.031900`
   * **Longitud:** `-70.708100`
   * **URL de la imagen:** `https://unsplash.com`
   * **Fecha:** Seleccionar una fecha a **25 días o más** desde hoy.
   * **Duración (minutos):** `180`
   * **Precio por persona:** `35000`
   * **Capacidad máxima:** `15`
   * **Publicada:** Marcado (`True`)
   * *Resultado esperado:* Aparece en el catálogo general y en la API REST, pero **no** muestra pronóstico meteorológico al superar la ventana de 14 días.

3. **Experiencia 3 — No publicada (Oculta al público y a la API):**
   * **Nombre:** `Ruta Kayak Lago Villarrica (Borrador)`
   * **Descripción:** `Travesía guiada en kayak por la bahía.`
   * **Ubicación:** `Pucón`
   * **Latitud:** `-39.282200`
   * **Longitud:** `-71.954400`
   * **URL de la imagen:** `https://unsplash.com`
   * **Fecha:** Seleccionar una fecha dentro de los próximos 5 días.
   * **Duración (minutos):** `120`
   * **Precio por persona:** `20000`
   * **Capacidad máxima:** `8`
   * **Publicada:** Desmarcado (`False`)
   * *Resultado esperado:* No aparece en el catálogo ni en `/api/experiencias/`, y al consultar su ID directamente en `/api/experiencias/<id>/` retorna `404 Not Found`.

---

## 4. Endpoints de la API REST (Solo Lectura)

La API es pública, no requiere autenticación y admite únicamente peticiones `GET` (cualquier otro método como `POST`, `PUT`, `PATCH`, `DELETE`, `HEAD` u `OPTIONS` retorna `405 Method Not Allowed`):

| Método | Endpoint | Descripción |
| :--- | :--- | :--- |
| `GET` | `/api/experiencias/` | Retorna el listado en JSON de todas las experiencias publicadas. |
| `GET` | `/api/experiencias/?categoria=<nombre_o_id>` | Filtra las experiencias publicadas por categoría. |
| `GET` | `/api/experiencias/<id>/` | Retorna el detalle en JSON de una experiencia publicada (`200 OK`) o `404 Not Found` si no existe o no está publicada. |
