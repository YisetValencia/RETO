from pydantic import BaseModel, ConfigDict, EmailStr, model_validator
from datetime import date, datetime
from uuid import UUID
from typing import Optional
from enum import Enum


class HistorialResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id_historial: UUID
    id_solicitud: UUID
    estado_anterior: Optional[str]
    estado_nuevo: str
    id_actor: UUID
    comentario: Optional[str]
    fecha_creacion: datetime
    
    
    
class TipoSolicitudEnum(str, Enum):
    vacaciones = "Vacaciones"
    personal = "Personal"
    otro = "Otro"


class EstadoSolicitudEnum(str, Enum):
    pendiente_jefe = "pendiente_jefe"
    rechazada_jefe = "rechazada_jefe"
    pendiente_rrhh = "pendiente_rrhh"
    confirmada_rrhh = "confirmada_rrhh"
    rechazada_rrhh = "rechazada_rrhh"


class SolicitudCreate(BaseModel):
    id_usuario: UUID
    fecha_inicio: date
    fecha_fin: date
    tipo: TipoSolicitudEnum
    motivo: Optional[str] = None

    @model_validator(mode="after")
    def validar_fechas(self):
        if self.fecha_fin < self.fecha_inicio:
            raise ValueError("fecha_fin no puede ser anterior a fecha_inicio")
        return self


class SolicitudResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id_solicitud: UUID
    id_usuario: UUID
    fecha_inicio: date
    fecha_fin: date
    dias_habiles: int
    tipo: TipoSolicitudEnum
    motivo: Optional[str]
    estado: EstadoSolicitudEnum
    comentario_jefe: Optional[str]
    comentario_rrhh: Optional[str]
    fecha_creacion: datetime
    fecha_edicion: Optional[datetime]


class DecisionJefeRequest(BaseModel):
    accion: str 
    comentario: str
    id_actor: UUID  

    @model_validator(mode="after")
    def validar_accion(self):
        if self.accion not in ("Aprobar", "Rechazar"):
            raise ValueError("accion debe ser 'Aprobar' o 'Rechazar'")
        return self


class DecisionRRHHRequest(BaseModel):
    accion: str  
    comentario: str
    id_actor: UUID  

    @model_validator(mode="after")
    def validar_accion(self):
        if self.accion not in ("Confirmar", "Rechazar"):
            raise ValueError("accion debe ser 'Confirmar' o 'Rechazar'")
        return self


class DiasHabilesPreview(BaseModel):
    fecha_inicio: date
    fecha_fin: date
    dias_habiles: int
    
    
class RolEnum(str, Enum):
    empleado = "Empleado"
    jefe = "Jefe"
    rrhh = "RRHH"


class UsuarioBase(BaseModel):
    nombre: str
    email: EmailStr
    rol: RolEnum
    id_jefe: Optional[UUID] = None
    fecha_ingreso: date


class UsuarioCreate(UsuarioBase):
    pass


class UsuarioResponse(UsuarioBase):
    model_config = ConfigDict(from_attributes=True)

    id_usuario: UUID
    activo: bool
    fecha_creacion: datetime


class SaldoResponse(BaseModel):
    id_usuario: UUID
    dias_acumulados: float
    dias_tomados: float
    dias_disponibles: float