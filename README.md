# InduBid-Analyzer

Sistema de análisis y automatización de subastas industriales desarrollado para la extracción, procesamiento y visualización de información mediante técnicas de scraping y procesamiento de datos.

---

# Características

* Scraping automatizado de información
* Procesamiento y análisis de datos
* Gestión de notificaciones
* Parser de contenido
* Backend en Python
* Arquitectura modular
* Integración con base de datos
* Frontend para visualización

---

# Estructura del proyecto

```plaintext
InduBid-Analyzer/
│
├── api/
├── database/
├── frontend/
├── notificaciones/
├── parser/
├── scraper/
├── .gitignore
├── main.py
├── start.bat
└── README.md
```

---

# Tecnologías utilizadas

* Python
* MongoDB
* HTML
* CSS
* JavaScript
* APIs
* Web Scraping

---

# Instalación

## 1. Clonar el repositorio

```bash
git clone https://github.com/Daniela477/InduBid-Analyzer.git
```

---

## 2. Entrar al proyecto

```bash
cd InduBid-Analyzer
```

---

## 3. Crear entorno virtual

### Windows

```bash
python -m venv venv
venv\Scripts\activate
```

### Linux / Mac

```bash
python3 -m venv venv
source venv/bin/activate
```

---

## 4. Instalar dependencias

```bash
pip install -r requirements.txt
```

---

# Variables de entorno

Crear un archivo `.env` en la raíz del proyecto:

```env
MONGO_URI=
DB_NAME=
PORT=
```

---

# Ejecución

```bash
python main.py
```

o ejecutar:

```bash
start.bat
```

---

# Objetivo del proyecto

Automatizar la recopilación y análisis de información relacionada con subastas industriales para optimizar procesos de consulta, monitoreo y análisis de datos.

---

# Autor

Daniela Gómez Naranjo

---

# Licencia

Proyecto académico y de desarrollo experimental.
