# Unsloth Docker (NVIDIA) — imagen para cargar sin internet

Imagen oficial de Unsloth para GPUs NVIDIA, bajada de Docker Hub y partida en
trozos para poder descargarla sin iniciar sesión y cargarla en el servidor
Ubuntu con la RTX 4090.

## Qué imagen es

- Imagen: `unsloth/unsloth:latest` (plataforma `linux/amd64`)
- Digest: `sha256:c142015c138e6d48eb78d283b0218f7eb7f967956e50da85e70ae23a36ed6ed0`
- Bajada: 2026-12-31
- Tarball completo: `unsloth-latest.tar`, 13.067.128.320 bytes (13 GB)
- SHA-256 del tarball: `52e6d0dfe7f3c9f06e3b4f63644abc429bdbdfdbff2d1e2c5e099c0340476534`
- Partes: 7 archivos `unsloth-latest.tar.part-aa` … `part-ag` (6 de
  1.992.294.400 bytes y la última de 1.113.361.920 bytes), guardadas por
  Ciri. OJO: no están subidas a este repo: GitHub limita la subida web a
  25 MB por archivo y el conector de Ciri no sube assets de Release. La vía
  recomendada mientras el servidor Ubuntu tenga internet es `docker pull`
  directo en el servidor; esta nota guarda digest y hashes para verificar
  que es la misma imagen.

SHA-256 de cada parte:

```text
6f320b7cf18555aa63e5b4258f7978f3b0ad73034b46220edaf00bf2080950bb  unsloth-latest.tar.part-aa
f412e90ad755bc1451a8c2d772e14d4c73f9a299436c3bcdce4069dd7dfc5ac5  unsloth-latest.tar.part-ab
b6ef800cc16b2291bd100373fe851f3c54e64fb0e49e399fee81d35162d0edaf  unsloth-latest.tar.part-ac
ecfa48782cdd0c006b660a227915c03a98827833cb37c440b257c192bf87ad69  unsloth-latest.tar.part-ad
6d2957d8677e559c99cf234aecc2528c05bcde4deb01f68e9f04f6acb090b715  unsloth-latest.tar.part-ae
8fa26e6ae434490afaccaa8942fef4f2fbe6eebb3d5199b4657f1ed8d1442366  unsloth-latest.tar.part-af
8bcd4ef6cea2819efa4734b67de44895da92469c3ff3896629fe37d74e51d92e  unsloth-latest.tar.part-ag
```

## Descargar las partes sin sesión

En Ubuntu, desde la carpeta donde quieras dejar la imagen:

```bash
for p in aa ab ac ad ae af ag; do curl -LO "https://github.com/Gothan15/muse-entregas/releases/download/unsloth-latest-2026-12-31/unsloth-latest.tar.part-$p"; done
```

## Recomponer y verificar

```bash
cat unsloth-latest.tar.part-* > unsloth-latest.tar
sha256sum unsloth-latest.tar
```

El SHA-256 debe ser el del tarball completo indicado arriba
(`52e6d0df…476534`). Si no coincide, alguna parte bajó mal: compáralas con
la lista de SHA-256 por parte y vuelve a bajar solo la que falle.

## Cargar la imagen en Docker

```bash
docker load -i unsloth-latest.tar
docker images unsloth/unsloth
```

Debe aparecer `unsloth/unsloth:latest`. Ya puedes borrar las partes y el tar
si necesitas el espacio.

## Arrancar Unsloth (comando oficial para NVIDIA)

Requisitos: driver NVIDIA 550.54 o más nuevo y NVIDIA Container Toolkit.
Ejecútalo desde la carpeta de tu proyecto: esa carpeta se monta como
`/workspace/host` dentro del contenedor. Unsloth Studio queda en el puerto
8000 y JupyterLab en el 8888.

Cambia `CAMBIA-ESTA-CLAVE` por tu contraseña de Jupyter antes de ejecutarlo.

```bash
docker run -d --name unsloth --gpus all --ipc=host \
  --ulimit memlock=-1 --ulimit stack=67108864 \
  -p 8000:8000 -p 8888:8888 \
  -e JUPYTER_PASSWORD="CAMBIA-ESTA-CLAVE" \
  -v "$PWD":/workspace/host \
  -v unsloth-workspace:/workspace \
  -v "$HOME/.cache/huggingface":/workspace/.cache/huggingface \
  -v unsloth-studio:/opt/unsloth-studio \
  unsloth/unsloth
```

Los volúmenes `unsloth-workspace`, la caché de Hugging Face y
`unsloth-studio` conservan notebooks, modelos y los datos de Studio entre
reinicios del contenedor.
