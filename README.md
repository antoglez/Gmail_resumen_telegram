# Leemail v2 - Gmail Summarizer & Telegram Notifier

Leemail v2 es una aplicación de escritorio potente y ligera que monitoriza tus cuentas de Gmail en tiempo real, resume los correos entrantes utilizando la tecnología de **Groq (Llama 3)** y te envía un resumen ejecutivo directamente a tu bot de **Telegram**.

## ✨ Características

- **Monitorización Multicuenta**: Vigila varias cuentas de Gmail simultáneamente.
- **Resúmenes Inteligentes**: Utiliza el modelo `llama-3.3-70b-versatile` de Groq para resúmenes precisos y rápidos.
- **Notificaciones Instantáneas**: Recibe el contenido esencial de tus correos en Telegram sin abrir la bandeja de entrada.
- **Seguridad**: Configuración sencilla mediante IMAP y Contraseñas de Aplicación de Google.
- **Interfaz Moderna**: Dashboard oscuro construido con PyQt6.

## 🚀 Requisitos Previos

1. **Python 3.10+** instalado.
2. Una **API Key de Groq**. Consíguela gratis en [Groq Console](https://console.groq.com/).
3. Un **Bot de Telegram**. Créalo con [@BotFather](https://t.me/botfather).
4. Tu **Telegram Chat ID**. Consíguelo con [@userinfobot](https://t.me/userinfobot).
5. **Contraseña de Aplicación de Gmail**:
   - Activa la Verificación en Dos Pasos en tu cuenta de Google.
   - Genera una "Contraseña de aplicación" para Correo/Windows.

## 🛠️ Instalación

1. Clona este repositorio:
   ```bash
   git clone https://github.com/tu-usuario/leemail2.git
   cd leemail2
   ```

2. Instala las dependencias:
   ```bash
   pip install PyQt6 requests python-dotenv
   ```

3. Configura las variables de entorno:
   Crea un archivo `.env` en la raíz del proyecto basándote en el ejemplo:
   ```env
   GROQ_API_KEY=tu_api_key_de_groq
   TELEGRAM_BOT_TOKEN=tu_token_de_bot
   TELEGRAM_CHAT_ID=tu_chat_id
   ```

## 🖥️ Uso

1. Ejecuta la aplicación:
   ```bash
   python main.py
   ```
2. Haz clic en **Add Account** y añade tu dirección de Gmail junto con la contraseña de aplicación de 16 caracteres.
3. Haz clic en **Start/Restart** si la cuenta no aparece como activa.
4. Relájate y recibe tus resúmenes en Telegram cuando lleguen nuevos correos.

## 🔒 Privacidad

Este proyecto NO guarda tus credenciales en la nube. Todo se almacena localmente en un archivo `accounts.json` cifrado por la seguridad de tu propio equipo. Asegúrate de nunca subir tu archivo `.env` o `accounts.json` a repositorios públicos.

---
Desarrollado con ❤️ por Pedro IA.
