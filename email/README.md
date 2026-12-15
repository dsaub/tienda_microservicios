# Worker de correo

Consume la cola `alarm_queue` de Redis y envía los correos en orden por STARTTLS.
Reutiliza la sesión SMTP autenticada mientras el servidor la mantenga abierta.
Si se pierde, se reconecta antes de enviar el siguiente correo; no reintenta un
envío que ya empezó, porque el servidor podría haberlo aceptado.

Las traducciones compiladas y la resolución de idiomas se guardan en memoria.
Reinicia el worker al añadir o modificar archivos de traducción.

Pruebas locales, sin servidores Redis ni SMTP: `uv run --frozen python -m unittest discover -s tests`.