Instala Git, Python y Node.js.

Abre la terminal y escribe:

git clone URL_DE_TU_REPOSITORIO_DE_GITHUB



1. Configurar el Backend (Django)
Abre la terminal en la carpeta del backend y ejecuta:

Bash
# 1. Crear un nuevo entorno virtual
python -m venv venv

# 2. Activarlo (Windows)
.\venv\Scripts\activate

# 3. Instalar las librerías (Django, JWT, etc.)
pip install -r requirements.txt

# 4. Asegúrate de que la base de datos esté lista
python manage.py migrate
python manage.py runserver


Gemini ha dicho
Esta es la pregunta clave para cualquier desarrollador. Mover un proyecto de una computadora a otra no es solo copiar archivos; se trata de mover el entorno de desarrollo completo para que el código se ejecute exactamente igual allá que acá.

Tienes dos caminos: el rápido (USB/Zip) y el profesional (GitHub). Te recomiendo el profesional, pero aquí te explico ambos para que elijas.

Opción A: El Camino Profesional (GitHub)
Esta es la mejor opción porque te sirve como respaldo y para tu defensa de tesis (puedes mostrar tu historial de código).

En tu computadora actual:

Crea un repositorio en GitHub.

En la carpeta raíz de tu proyecto (donde ves front y back), abre la terminal y ejecuta:

Bash
git init
git add .
git commit -m "Versión final del Tutor Inteligente"
git branch -M main
git remote add origin URL_DE_TU_REPOSITORIO_DE_GITHUB
git push -u origin main
En la computadora nueva:

Instala Git, Python y Node.js.

Abre la terminal y escribe:

Bash
git clone URL_DE_TU_REPOSITORIO_DE_GITHUB
Opción B: El Camino Rápido (USB o Carpeta Comprimida)
Si decides copiar la carpeta a un USB, ¡CUIDADO! No debes copiar todo. Hay carpetas "basura" que son pesadísimas y se regeneran solas.

Qué NO copiar (Bórralas o exclúyelas):

En el Backend: La carpeta venv (el entorno virtual).

En el Frontend: La carpeta node_modules (donde están las librerías de React).

Pasos críticos para "revivir" el proyecto en la otra compu
Una vez que tengas los archivos en la nueva computadora, el código no correrá por sí solo. Tienes que reconstruir los motores:

1. Configurar el Backend (Django)
Abre la terminal en la carpeta del backend y ejecuta:

Bash
# 1. Crear un nuevo entorno virtual
python -m venv venv

# 2. Activarlo (Windows)
.\venv\Scripts\activate

# 3. Instalar las librerías (Django, JWT, etc.)
pip install -r requirements.txt

# 4. Asegúrate de que la base de datos esté lista
python manage.py migrate
python manage.py runserver
2. Configurar el Frontend (React + Vite + Shadcn)
Abre otra terminal en la carpeta del frontend y ejecuta:

Bash
# 1. Instalar pnpm si no lo tienes (npm install -g pnpm)
# 2. Instalar todas las dependencias (React, Shadcn, Tailwind)
pnpm install

# 3. Correr el proyecto
pnpm run dev
