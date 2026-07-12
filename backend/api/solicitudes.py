"""
Endpoints de gestión de solicitudes de vacaciones.

Flujo de estados:
pendiente_jefe -> aprobada_jefe -> pendiente_rrhh -> confirmada_rrhh
              (o rechazada_jefe)                (o rechazada_rrhh)

- POST   /solicitudes/                              : crear una solicitud
- GET    /solicitudes/                               : listar todas las solicitudes
- GET    /solicitudes/{id_solicitud}                 : obtener una solicitud por id
- GET    /solicitudes/{id_solicitud}/historial       : ver el historial de una solicitud
- GET    /solicitudes/usuario/{id_usuario}           : solicitudes de un usuario
- GET    /solicitudes/jefe/{id_jefe}/pendientes      : solicitudes pendientes de un jefe
- GET    /solicitudes/rrhh/pendientes                : solicitudes pendientes de RRHH
- PATCH  /solicitudes/{id_solicitud}/decision-jefe   : aprobar/rechazar como jefe
- PATCH  /solicitudes/{id_solicitud}/decision-rrhh   : confirmar/rechazar como RRHH
"""

from typing import List, Optional
from uuid import UUID
from datetime import date, datetime

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, ConfigDict
from sqlalchemy.orm import Session

from database.config import get_db
from crud import solicitud_crud
from crud import historial_solicitud_crud
from crud.solicitud_crud import TransicionInvalidaError, SaldoInsuficienteError

router = APIRouter(prefix="/solicitudes", tags=["solicitudes"])


class SolicitudCreate(BaseModel):
    id_usuario: UUID
    fecha_inicio: date
    fecha_fin: date
    tipo: str
    motivo: Optional[str] = None


class DecisionJefe(BaseModel):
    accion: str  
    comentario: Optional[str] = None
    id_actor: UUID


class DecisionRRHH(BaseModel):
    accion: str  
    comentario: Optional[str] = None
    id_actor: UUID


class SolicitudResponse(BaseModel):
    id_solicitud: UUID
    id_usuario: UUID
    fecha_inicio: date
    fecha_fin: date
    dias_habiles: int
    tipo: str
    motivo: Optional[str] = None
    estado: str
    comentario_jefe: Optional[str] = None
    comentario_rrhh: Optional[str] = None
    id_usuario_crea: UUID
    id_usuario_edita: Optional[UUID] = None
    fecha_creacion: datetime
    fecha_edicion: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)


class HistorialResponse(BaseModel):
    id_historial: UUID
    id_solicitud: UUID
    estado_anterior: Optional[str] = None
    estado_nuevo: str
    id_actor: UUID
    comentario: Optional[str] = None
    fecha_creacion: datetime

    model_config = ConfigDict(from_attributes=True)


@router.post("/", response_model=SolicitudResponse, status_code=status.HTTP_201_CREATED)
async def crear_solicitud(solicitud_data: SolicitudCreate, db: Session = Depends(get_db)):
    """Crea una nueva solicitud de vacaciones (queda en estado pendiente_jefe)."""
    try:
        return solicitud_crud.crear_solicitud(
            db,
            id_usuario=solicitud_data.id_usuario,
            fecha_inicio=solicitud_data.fecha_inicio,
            fecha_fin=solicitud_data.fecha_fin,
            tipo=solicitud_data.tipo,
            motivo=solicitud_data.motivo,
        )
    except solicitud_crud.SaldoInsuficienteError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.get("/", response_model=List[SolicitudResponse])
async def listar_todas(db: Session = Depends(get_db)):
    """Lista todas las solicitudes, ordenadas por fecha de creación descendente."""
    return solicitud_crud.listar_todas(db)


@router.get("/usuario/{id_usuario}", response_model=List[SolicitudResponse])
async def listar_solicitudes_por_usuario(id_usuario: UUID, db: Session = Depends(get_db)):
    """Lista las solicitudes de un usuario específico."""
    return solicitud_crud.listar_solicitudes_por_usuario(db, id_usuario)


@router.get("/jefe/{id_jefe}/pendientes", response_model=List[SolicitudResponse])
async def listar_pendientes_jefe(id_jefe: UUID, db: Session = Depends(get_db)):
    """Lista las solicitudes de su equipo que están pendientes de decisión del jefe."""
    return solicitud_crud.listar_pendientes_jefe(db, id_jefe)


@router.get("/rrhh/pendientes", response_model=List[SolicitudResponse])
async def listar_pendientes_rrhh(db: Session = Depends(get_db)):
    """Lista las solicitudes pendientes de confirmación por RRHH."""
    return solicitud_crud.listar_pendientes_rrhh(db)


@router.get("/{id_solicitud}", response_model=SolicitudResponse)
async def obtener_solicitud(id_solicitud: UUID, db: Session = Depends(get_db)):
    """Obtiene una solicitud por su id."""
    solicitud = solicitud_crud.obtener_solicitud(db, id_solicitud)
    if not solicitud:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Solicitud no encontrada"
        )
    return solicitud


@router.get("/{id_solicitud}/historial", response_model=List[HistorialResponse])
async def obtener_historial(id_solicitud: UUID, db: Session = Depends(get_db)):
    """Obtiene la bitácora de cambios de estado de una solicitud."""
    return historial_solicitud_crud.listar_historial(db, id_solicitud)


@router.patch("/{id_solicitud}/decision-jefe", response_model=SolicitudResponse)
async def decidir_jefe(
    id_solicitud: UUID, decision: DecisionJefe, db: Session = Depends(get_db)
):
    """El jefe aprueba o rechaza una solicitud pendiente de su equipo."""
    try:
        return solicitud_crud.decidir_jefe(
            db,
            id_solicitud,
            accion=decision.accion,
            comentario=decision.comentario,
            id_actor=decision.id_actor,
        )
    except TransicionInvalidaError as e:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(e))
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))


@router.patch("/{id_solicitud}/decision-rrhh", response_model=SolicitudResponse)
async def decidir_rrhh(
    id_solicitud: UUID, decision: DecisionRRHH, db: Session = Depends(get_db)
):
    """RRHH confirma o rechaza una solicitud ya aprobada por el jefe."""
    try:
        return solicitud_crud.decidir_rrhh(
            db,
            id_solicitud,
            accion=decision.accion,
            comentario=decision.comentario,
            id_actor=decision.id_actor,
        )
    except TransicionInvalidaError as e:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(e))
    except SaldoInsuficienteError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
