"""Caso de uso: cargar una fuente normativa versionada en la base de conocimiento."""

from __future__ import annotations

from dataclasses import dataclass

from asambleasegura.domain.conocimiento_normativo.citas import fragmentar_por_articulo
from asambleasegura.domain.conocimiento_normativo.errores import VersionDocumentoModificada
from asambleasegura.domain.conocimiento_normativo.modelos import DocumentoNormativo
from asambleasegura.application.conocimiento_normativo.privacidad import GuardiaPrivacidad
from asambleasegura.ports.conocimiento_normativo import PuertoEmbeddings, RepositorioConocimiento


@dataclass(frozen=True)
class ResultadoIndexacion:
    documento_id: str
    version: str
    huella: str
    fragmentos: int


class IndexarDocumentoNormativo:
    def __init__(
        self,
        repositorio: RepositorioConocimiento,
        embeddings: PuertoEmbeddings,
        privacidad: GuardiaPrivacidad,
    ) -> None:
        self._repo = repositorio
        self._emb = embeddings
        self._privacidad = privacidad

    def ejecutar(self, documento: DocumentoNormativo) -> ResultadoIndexacion:
        previa = self._repo.huella_registrada(documento.clave, documento.version)
        if previa is not None and previa != documento.huella:
            raise VersionDocumentoModificada(
                f"{documento.clave}@{documento.version} ya existe con otro texto; publique una versión nueva."
            )
        fragmentos = fragmentar_por_articulo(documento)
        if not fragmentos:
            raise ValueError("El documento no contiene artículos reconocibles ('ARTÍCULO N.').")
        # Los vectores se calculan sobre texto anonimizado: si el proveedor de embeddings
        # fuera externo, tampoco recibiría datos personales (NFR-08).
        textos = [self._privacidad.anonimizar(f.texto).texto for f in fragmentos]
        vectores = self._emb.embeber(textos)
        self._repo.guardar_documento(documento)
        self._repo.guardar_fragmentos(fragmentos, vectores)
        return ResultadoIndexacion(documento.clave, documento.version, documento.huella, len(fragmentos))
