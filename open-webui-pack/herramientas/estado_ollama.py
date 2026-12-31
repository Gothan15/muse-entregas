"""
title: Estado de Ollama
description: Consulta en solo lectura la versión de Ollama, los modelos instalados y los cargados en memoria.
version: 1.0.0
author: Gothan
"""

import asyncio
import json
import urllib.error
import urllib.request
from urllib.parse import urlparse

from pydantic import BaseModel, Field


class Tools:
    class Valves(BaseModel):
        # Si Open WebUI corre en Docker y Ollama en el host, el valor habitual
        # es http://host.docker.internal:11434. Si ambos comparten red de
        # Docker, usa http://<nombre-del-contenedor-ollama>:11434.
        ollama_url: str = Field(
            default="http://host.docker.internal:11434",
            description="URL base de Ollama, sin barra final",
        )
        timeout_segundos: int = Field(
            default=10,
            description="Tiempo máximo de espera por petición",
        )

    def __init__(self):
        self.valves = self.Valves()

    def _url_base(self) -> str:
        url = self.valves.ollama_url.strip().rstrip("/")
        partes = urlparse(url)
        if partes.scheme not in ("http", "https") or not partes.netloc:
            raise ValueError("La URL de Ollama de las Valves no es válida.")
        return url

    def _get_json(self, ruta: str) -> dict:
        # Petición GET de solo lectura; nunca se envían datos ni secretos.
        peticion = urllib.request.Request(
            self._url_base() + ruta,
            headers={"Accept": "application/json"},
        )
        with urllib.request.urlopen(
            peticion, timeout=max(1, min(self.valves.timeout_segundos, 60))
        ) as respuesta:
            return json.loads(respuesta.read().decode("utf-8", errors="replace"))

    async def _consultar(self, ruta: str) -> dict | str:
        try:
            return await asyncio.to_thread(self._get_json, ruta)
        except (urllib.error.URLError, TimeoutError, ValueError, json.JSONDecodeError) as error:
            return (
                f"No pude consultar Ollama en {self.valves.ollama_url} ({ruta}): {error}. "
                "Revisa la URL en las Valves de la herramienta: en Docker suele ser "
                "host.docker.internal:11434 o el nombre del contenedor de Ollama."
            )

    async def estado_ollama(self) -> str:
        """
        Muestra la versión de Ollama y qué modelos están cargados ahora en memoria, con su tamaño en VRAM.
        """
        version = await self._consultar("/api/version")
        if isinstance(version, str):
            return version
        cargados = await self._consultar("/api/ps")
        if isinstance(cargados, str):
            return cargados

        lineas = [f"Ollama {version.get('version', 'versión desconocida')}"]
        modelos = cargados.get("models") or []
        if not modelos:
            lineas.append("Ningún modelo cargado en memoria ahora mismo.")
        for modelo in modelos:
            vram_gb = (modelo.get("size_vram") or 0) / 1_000_000_000
            total_gb = (modelo.get("size") or 0) / 1_000_000_000
            lineas.append(
                f"- {modelo.get('name', '?')}: {total_gb:.1f} GB en total, "
                f"{vram_gb:.1f} GB en VRAM, expira {modelo.get('expires_at', '?')}"
            )
        return "\n".join(lineas)

    async def modelos_instalados(self) -> str:
        """
        Lista los modelos instalados en Ollama con su tamaño en disco. No descarga ni borra nada.
        """
        datos = await self._consultar("/api/tags")
        if isinstance(datos, str):
            return datos
        modelos = datos.get("models") or []
        if not modelos:
            return "Ollama no reporta ningún modelo instalado."
        lineas = [f"{len(modelos)} modelos instalados:"]
        for modelo in sorted(modelos, key=lambda m: m.get("name", "")):
            tamano_gb = (modelo.get("size") or 0) / 1_000_000_000
            lineas.append(f"- {modelo.get('name', '?')} ({tamano_gb:.1f} GB)")
        return "\n".join(lineas)
