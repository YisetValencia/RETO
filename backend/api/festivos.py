"""
Endpoints de gestión de festivos colombianos.

Los festivos son la base para el cálculo de días hábiles en las solicitudes.

- POST /festivos/ : registrar un festivo
- GET  /festivos/ : listar festivos (opcionalmente filtrados por año)
"""

from typing import List, Optional
from uuid import UUID
from datetime import date, datetime

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, ConfigDict
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from database.config import get_db
from crud import festivo_crud

router = APIRouter(prefix="/festivos", tags=["festivos"])


class FestivoCreate(BaseModel):
    fecha: date
    descripcion: str
    id_usuario_crea: Optional[UUID] = None


class FestivoResponse(BaseModel):
    id_festivo: UUID
    fecha: date
    descripcion: str
    id_usuario_crea: Optional[UUID] = None
    fecha_creacion: datetime

    model_config = ConfigDict(from_attributes=True)


@router.post("/", response_model=FestivoResponse, status_code=status.HTTP_201_CREATED)
async def crear_festivo(festivo_data: FestivoCreate, db: Session = Depends(get_db)):
    """Registra un nuevo festivo."""
    try:
        return festivo_crud.crear_festivo(
            db,
            fecha=festivo_data.fecha,
            descripcion=festivo_data.descripcion,
            id_usuario_crea=festivo_data.id_usuario_crea,
        )
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Ya existe un festivo registrado en esa fecha",
        )


@router.get("/", response_model=List[FestivoResponse])
async def listar_festivos(anio: Optional[int] = None, db: Session = Depends(get_db)):
    """Lista los festivos registrados, opcionalmente filtrados por año."""
    return festivo_crud.listar_festivos(db, anio=anio)
