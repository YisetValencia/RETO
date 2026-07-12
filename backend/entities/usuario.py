from sqlalchemy import UUID, Column, DateTime, String, Boolean, Date, ForeignKey, func
from sqlalchemy.orm import relationship
from database.config import Base
from entities.solicitud import Solicitud
import uuid


class Usuario(Base):
    """
    Representa la entidad de usuario del sistema (empleado, jefe o RRHH).
    El rol determina qué acciones puede ejecutar sobre las solicitudes.
    """
    __tablename__ = 'usuario'

    id_usuario = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    nombre = Column(String(100), nullable=False)
    email = Column(String(150), nullable=False, unique=True)
    rol = Column(String(20), nullable=False)  
    id_jefe = Column(UUID(as_uuid=True), ForeignKey('usuario.id_usuario'), nullable=True)
    fecha_ingreso = Column(Date, nullable=False)
    activo = Column(Boolean, default=True, nullable=False)

    id_usuario_crea = Column(UUID(as_uuid=True), ForeignKey("usuario.id_usuario"), nullable=True)
    id_usuario_edita = Column(UUID(as_uuid=True), ForeignKey("usuario.id_usuario"), nullable=True)
    fecha_creacion = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    fecha_edicion = Column(DateTime(timezone=True), onupdate=func.now(), nullable=True)

    jefe = relationship("Usuario", remote_side=[id_usuario], foreign_keys=[id_jefe])
    solicitudes = relationship(
        "Solicitud",
        back_populates="usuario",
        foreign_keys=[Solicitud.id_usuario]
    )
    usuario_crea = relationship("Usuario", remote_side=[id_usuario], foreign_keys=[id_usuario_crea])
    usuario_edita = relationship("Usuario", remote_side=[id_usuario], foreign_keys=[id_usuario_edita])

    def __repr__(self):
        return f"<Usuario(id={self.id_usuario}, nombre={self.nombre}, rol={self.rol}, activo={self.activo})>"