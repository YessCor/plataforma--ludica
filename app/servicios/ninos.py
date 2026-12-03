"""Lógica de negocio para el ingreso de niños y selección de avatar."""

from typing import Literal

from pydantic import BaseModel
from sqlmodel import Session, select

from app.modelos import Clase, Nino

AVATARES: tuple[str, ...] = (
    "colibri",
    "tortuga",
    "delfin",
    "jaguar",
    "buho",
    "rana",
)

AvatarValido = Literal["colibri", "tortuga", "delfin", "jaguar", "buho", "rana"]


class NinoLectura(BaseModel):
    """Representación pública de un niño en la clase o en sesión."""

    id: int
    alias: str
    avatar: str


class IngresoEntrada(BaseModel):
    """Datos para iniciar la sesión de un niño."""

    codigo: str
    nino_id: int
    avatar: AvatarValido


def obtener_clase_por_codigo(sesion: Session, codigo: str) -> Clase | None:
    """Busca una clase por su código normalizado en mayúsculas."""
    codigo_normalizado = codigo.strip().upper()
    return sesion.exec(select(Clase).where(Clase.codigo == codigo_normalizado)).first()


def listar_ninos_por_clase(sesion: Session, codigo: str) -> list[Nino] | None:
    """Lista los niños de una clase ordenados por id, o None si la clase no existe."""
    clase = obtener_clase_por_codigo(sesion, codigo)
    if clase is None:
        return None
    return list(
        sesion.exec(
            select(Nino).where(Nino.clase_id == clase.id).order_by(Nino.id)
        ).all()
    )


def ingresar_nino(
    sesion: Session,
    codigo: str,
    nino_id: int,
    avatar: str,
) -> Nino | None:
    """Actualiza el avatar del niño si pertenece a la clase indicada."""
    clase = obtener_clase_por_codigo(sesion, codigo)
    if clase is None:
        return None
    nino = sesion.get(Nino, nino_id)
    if nino is None or nino.clase_id != clase.id:
        return None
    nino.avatar = avatar
    sesion.add(nino)
    sesion.commit()
    sesion.refresh(nino)
    return nino
