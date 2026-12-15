# Worker de correo

Consume la cola `alarm_queue` de Redis y envía los correos en orden.
Con `SMTP_SSL=true`, usa TLS implícito (normalmente en el puerto 465); con
`SMTP_SSL=false`, usa STARTTLS (normalmente en el puerto 587).
Reutiliza la sesión SMTP autenticada mientras el servidor la mantenga abierta.
Si se pierde, se reconecta antes de enviar el siguiente correo; no reintenta un
envío que ya empezó, porque el servidor podría haberlo aceptado.

Las traducciones compiladas y la resolución de idiomas se guardan en memoria.
Reinicia el worker al añadir o modificar archivos de traducción.

Pruebas locales, sin servidores Redis ni SMTP: `uv run --frozen python -m unittest discover -s tests`.

En despliegues con Ansible, la configuración Compose del worker establece
`REDIS_HOST` a la IP privada del servidor de correo, donde se ejecuta Redis.
Configura la misma contraseña de Redis en los archivos de entorno de ambos.

El worker elimina los mensajes de la cola antes de enviarlos. Un error de
procesamiento o SMTP puede provocar la pérdida de un mensaje.
