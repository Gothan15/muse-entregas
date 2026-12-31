"""
title: Guardar en conocimiento
author: Gothan
version: 1.0.0
description: Lista las bases de conocimiento, guarda notas en la que encaje y crea una base nueva si el tema no encaja en ninguna. Usa la API de la propia instancia de Open WebUI.
"""

import asyncio
import json
import re
import urllib.request
import urllib.error
import uuid

from pydantic import BaseModel, Field


class Tools:
    class Valves(BaseModel):
        base_url: str = Field(
            default="http://localhost:8080",
            description="URL de esta instancia de Open WebUI vista desde el proceso que ejecuta la herramienta (en Docker suele ser http://localhost:8080).",
        )
        api_key: str = Field(
            default="",
            description="API key de tu cuenta de Open WebUI (Settings > Account > API Keys). Sin ella la herramienta no puede guardar nada.",
        )

    def __init__(self):
        self.valves = self.Valves()

    # ---------- llamadas a la API de Open WebUI ----------
    def _api(self, metodo, ruta, cuerpo=None, datos=None, tipo=None):
        url = self.valves.base_url.rstrip("/") + ruta
        cabeceras = {"Authorization": f"Bearer {self.valves.api_key}"}
        if tipo:
            cabeceras["Content-Type"] = tipo
        elif cuerpo is not None:
            cabeceras["Content-Type"] = "application/json"
            datos = json.dumps(cuerpo).encode()
        peticion = urllib.request.Request(url, data=datos, headers=cabeceras, method=metodo)
        try:
            with urllib.request.urlopen(peticion, timeout=120) as respuesta:
                texto = respuesta.read().decode("utf-8", "replace")
                return json.loads(texto) if texto else {}
        except urllib.error.HTTPError as error:
            detalle = error.read().decode("utf-8", "replace")[:300]
            raise RuntimeError(f"Open WebUI respondió {error.code}: {detalle}")
        except Exception as error:
            raise RuntimeError(f"No se pudo contactar con Open WebUI en {url}: {error}")

    def _bases(self):
        resultado = self._api("GET", "/api/v1/knowledge/?page=1")
        return resultado.get("items", resultado if isinstance(resultado, list) else [])

    def _sin_clave(self):
        return (
            "Falta la API key: créala en Settings > Account > API Keys y pégala "
            "en las Valves de la herramienta Guardar en conocimiento."
        )

    # ---------- funciones para el modelo ----------
    async def listar_bases(self) -> str:
        """
        Lista las bases de conocimiento existentes con su descripción.
        Úsala antes de guardar para elegir la base que encaje con el tema.
        """
        if not self.valves.api_key:
            return self._sin_clave()
        try:
            bases = await asyncio.to_thread(self._bases)
        except RuntimeError as error:
            return str(error)
        if not bases:
            return "No hay ninguna base de conocimiento todavía."
        return "\n".join(
            f"- {b.get('name')}: {b.get('description') or 'sin descripción'}" for b in bases
        )

    async def guardar(
        self,
        base: str,
        titulo: str,
        contenido: str,
        descripcion_base: str = "",
    ) -> str:
        """
        Guarda una nota en una base de conocimiento; si la base no existe, la crea.
        :param base: nombre exacto de la base destino (usa listar_bases antes; crea una nueva solo si el tema no encaja en ninguna existente)
        :param titulo: título corto de la nota
        :param contenido: texto completo en Markdown, autocontenido y con fecha y fuente si aplica
        :param descripcion_base: descripción de la base, solo si hay que crearla
        """
        if not self.valves.api_key:
            return self._sin_clave()
        if not contenido.strip():
            return "El contenido está vacío; no se guardó nada."

        def _guardar():
            bases = self._bases()
            destino = next(
                (b for b in bases if b.get("name", "").lower() == base.strip().lower()),
                None,
            )
            creada = False
            if destino is None:
                destino = self._api(
                    "POST",
                    "/api/v1/knowledge/create",
                    {"name": base.strip(), "description": descripcion_base.strip()},
                )
                creada = True
            nombre_archivo = re.sub(r"[^a-z0-9]+", "-", titulo.lower()).strip("-") or "nota"
            texto = f"# {titulo.strip()}\n\n{contenido.strip()}\n"
            frontera = uuid.uuid4().hex
            partes = [
                f"--{frontera}\r\n".encode(),
                (
                    f'Content-Disposition: form-data; name="file"; '
                    f'filename="{nombre_archivo}.md"\r\nContent-Type: text/markdown\r\n\r\n'
                ).encode(),
                texto.encode(),
                f"\r\n--{frontera}\r\n".encode(),
                b'Content-Disposition: form-data; name="metadata"\r\n\r\n',
                json.dumps({"knowledge_id": destino["id"]}).encode(),
                f"\r\n--{frontera}--\r\n".encode(),
            ]
            archivo = self._api(
                "POST",
                "/api/v1/files/?process_in_background=false",
                datos=b"".join(partes),
                tipo=f"multipart/form-data; boundary={frontera}",
            )
            estado = (archivo.get("data") or {}).get("status")
            aviso = "" if estado in (None, "completed") else f" (indexado: {estado})"
            return (
                f"{'Base creada y nota guardada' if creada else 'Nota guardada'} "
                f"en «{destino.get('name', base)}»: {titulo.strip()}{aviso}"
            )

        try:
            return await asyncio.to_thread(_guardar)
        except RuntimeError as error:
            return str(error)
