"""
Endpoints de gestión de usuarios (empleados, jefes y RRHH).

- POST   /usuarios/                      : crear un usuario
- GET    /usuarios/                      : listar usuarios (opcionalmente por rol)
- GET    /usuarios/{id_usuario}          : obtener un usuario por id
- GET    /usuarios/{id_usuario}/equipo   : listar el equipo a cargo de un jefe
- GET    /usuarios/{id_usuario}/saldo    : calcular el saldo de días disponibles
- PUT    /usuarios/{id_usuario}          : actualizar datos de un usuario
- DELETE /usuarios/{id_usuario}          : desactivar (baja lógica) un usuario
"""

from typing import List, Optional
from uuid import UUID
from datetime import date, datetime

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, ConfigDict
from sqlalchemy.orm import Session

from database.config import get_db
from crud import usuario_crud

router = APIRouter(prefix="/usuarios", tags=["usuarios"])


class UsuarioCreate(BaseModel):
    nombre: str
    email: str
    rol: str
    fecha_ingreso: date
    id_jefe: Optional[UUID] = None


class UsuarioUpdate(BaseModel):
    id_actor: UUID
    nombre: Optional[str] = None
    email: Optional[str] = None
    rol: Optional[str] = None
    fecha_ingreso: Optional[date] = None
    id_jefe: Optional[UUID] = None


class UsuarioResponse(BaseModel):
    id_usuario: UUID
    nombre: str
    email: str
    rol: str
    id_jefe: Optional[UUID] = None
    fecha_ingreso: date
    activo: bool
    fecha_creacion: datetime
    fecha_edicion: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)


class SaldoResponse(BaseModel):
    id_usuario: UUID
    dias_acumulados: float
    dias_tomados: float
    dias_disponibles: float


@router.post("/", response_model=UsuarioResponse, status_code=status.HTTP_201_CREATED)
async def crear_usuario(usuario_data: UsuarioCreate, db: Session = Depends(get_db)):
    """Crea un nuevo usuario (empleado, jefe o RRHH)."""
    try:
        return usuario_crud.crear_usuario(
            db,
            nombre=usuario_data.nombre,
            email=usuario_data.email,
            rol=usuario_data.rol,
            fecha_ingreso=usuario_data.fecha_ingreso,
            id_jefe=usuario_data.id_jefe,
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Error al crear usuario: {str(e)}",
        )


@router.get("/", response_model=List[UsuarioResponse])
async def listar_usuarios(rol: Optional[str] = None, db: Session = Depends(get_db)):
    """Lista los usuarios activos, opcionalmente filtrados por rol."""
    return usuario_crud.listar_usuarios(db, rol=rol)


@router.get("/{id_usuario}", response_model=UsuarioResponse)
async def obtener_usuario(id_usuario: UUID, db: Session = Depends(get_db)):
    """Obtiene un usuario por su id."""
    usuario = usuario_crud.obtener_usuario(db, id_usuario)
    if not usuario:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Usuario no encontrado"
        )
    return usuario


@router.get("/{id_usuario}/equipo", response_model=List[UsuarioResponse])
async def listar_equipo_de_jefe(id_usuario: UUID, db: Session = Depends(get_db)):
    """Lista los empleados activos a cargo de un jefe."""
    return usuario_crud.listar_equipo_de_jefe(db, id_usuario)


@router.get("/{id_usuario}/saldo", response_model=SaldoResponse)
async def obtener_saldo(id_usuario: UUID, db: Session = Depends(get_db)):
    """Calcula el saldo de días disponibles de vacaciones."""
    try:
        return usuario_crud.calcular_saldo(db, id_usuario)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))


@router.put("/{id_usuario}", response_model=UsuarioResponse)
async def actualizar_usuario(
    id_usuario: UUID, usuario_data: UsuarioUpdate, db: Session = Depends(get_db)
):
    """Actualiza los datos de un usuario existente."""
    campos = usuario_data.model_dump(exclude={"id_actor"}, exclude_unset=True)
    try:
        return usuario_crud.actualizar_usuario(
            db, id_usuario, id_actor=usuario_data.id_actor, **campos
        )
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))


@router.delete("/{id_usuario}", response_model=UsuarioResponse)
async def desactivar_usuario(
    id_usuario: UUID, id_actor: UUID, db: Session = Depends(get_db)
):
    """Da de baja lógica a un usuario (activo = False)."""
    try:
        return usuario_crud.desactivar_usuario(db, id_usuario, id_actor)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
