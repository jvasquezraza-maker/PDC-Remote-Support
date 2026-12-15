# PDC Remote Support 2026

Aplicación visual corporativa para Windows con el nombre **PDC Remote Support**, logo PDC y crédito **Creado por ING. Harry Vásquez**.

## Qué hace

La aplicación sirve como interfaz corporativa y lanzador del motor de conexión RustDesk. El control remoto, chat, transferencia de archivos y cifrado son proporcionados por RustDesk mediante sus servidores públicos predeterminados.

## Compilar el ejecutable

1. Instale Python 3.11, 3.12 o 3.13 y active **Add Python to PATH**.
2. Ejecute `INSTALAR_Y_COMPILAR.bat`.
3. El ejecutable aparecerá en:

   `dist\PDC Remote Support\PDC Remote Support.exe`

4. Coloque una copia legítima de `rustdesk.exe` dentro de esa misma carpeta.
5. Abra `PDC Remote Support.exe`.

## Uso sin compilar

Ejecute `EJECUTAR_CODIGO.bat`.

## Importante

Este paquete no incluye el binario de RustDesk. Debe obtenerse desde la distribución oficial. La aplicación no elimina ni reemplaza avisos, permisos o controles de consentimiento del motor remoto.

RustDesk es software de código abierto sujeto a su propia licencia. Si se redistribuye una versión modificada de RustDesk, deben cumplirse sus obligaciones de licencia.
