# Odysseus en la Lenovo: recuperar la cuenta si olvidaste la contraseña

Método: apartar `data\auth.json` (respaldo y reset a la vez) y crear un admin
nuevo con `ODYSSEUS_ADMIN_USER` + `ODYSSEUS_ADMIN_PASSWORD` en el `.env`.
No hay recuperación por correo. Las demás cuentas y sus 2FA del archivo viejo
no pasan al nuevo: si eras el único usuario, ni se nota.

Todo en PowerShell, desde la carpeta de Odysseus (la que contiene
`launch-windows.ps1` y `data\`). Cada bloque es independiente.

## 1. Parar Odysseus

Ctrl+C en su ventana, o matar el proceso del puerto 7000:

```powershell
Get-NetTCPConnection -LocalPort 7000 -State Listen | ForEach-Object { Stop-Process -Id $_.OwningProcess -Force }
```

## 2. Apartar las cuentas (respaldo, no se borra nada)

```powershell
Move-Item .\data\auth.json .\data\auth.json.bak-2027-01-02
```

## 3. Poner la contraseña nueva en el .env

En Windows nativo hacen falta las dos variables; si falta una, vuelve a
preguntar en terminal. Cambia `TU-CLAVE-NUEVA` por la tuya. Si el `.env` ya
tenía esas líneas viejas, borra las anteriores para que no haya duplicadas.
Si editas con Bloc de notas, guarda como UTF-8 sin BOM: con BOM la primera
clave se ignora en silencio.

```powershell
Add-Content .env "`nODYSSEUS_ADMIN_USER=admin`nODYSSEUS_ADMIN_PASSWORD=TU-CLAVE-NUEVA"
```

## 4. Arrancar de nuevo

Al no encontrar `auth.json`, crea el admin con esa contraseña:

```powershell
powershell -ExecutionPolicy Bypass -File .\launch-windows.ps1
```

## 5. Entrar y limpiar

Entra en `http://127.0.0.1:7000` como `admin` con la clave nueva. Una vez
dentro, borra la línea `ODYSSEUS_ADMIN_PASSWORD` del `.env` para no dejarla
en texto plano, y guarda el `auth.json.bak-2027-01-02` por si quieres
revertir (para revertir: para Odysseus, borra el `auth.json` nuevo y
renombra el .bak de vuelta).
