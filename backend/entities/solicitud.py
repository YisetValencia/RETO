from sqlalchemy import UUID, Column, DateTime, String, Date, Integer, Text, ForeignKey, func
from sqlalchemy.orm import relationship
from database.config import Base
import uuid


class Solicitud(Base):
    """
    Representa la entidad de solicitud de vacaciones.
    Estado avanza de forma estricta:
    pendiente_jefe -> aprobada_jefe/rechazada_jefe -> pendiente_rrhh -> confirmada_rrhh/rechazada_rrhh
    """
    __tablename__ = 'solicitud'

    id_solicitud = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    id_usuario = Column(UUID(as_uuid=True), ForeignKey('usuario.id_usuario'), nullable=False)
    fecha_inicio = Column(Date, nullable=False)
    fecha_fin = Column(Date, nullable=False)
    dias_habiles = Column(Integer, nullable=False)  
    tipo = Column(String(20), nullable=False)  
    motivo = Column(Text, nullable=True)
    estado = Column(String(30), nullable=False, default="pendiente_jefe")

    comentario_jefe = Column(Text, nullable=True)
    comentario_rrhh = Column(Text, nullable=True)

    id_usuario_crea = Column(UUID(as_uuid=True), ForeignKey("usuario.id_usuario"), nullable=False)
    id_usuario_edita = Column(UUID(as_uuid=True), ForeignKey("usuario.id_usuario"), nullable=True)
    fecha_creacion = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    fecha_edicion = Column(DateTime(timezone=True), onupdate=func.now(), nullable=True)

    usuario = relationship("Usuario", foreign_keys=[id_usuario], back_populates="solicitudes")
    usuario_crea = relationship("Usuario", foreign_keys=[id_usuario_crea])
    usuario_edita = relationship("Usuario", foreign_keys=[id_usuario_edita])

    historial = relationship(
        "HistorialSolicitud",
        back_populates="solicitud",
        cascade="all, delete-orphan"
    )

    def __repr__(self):
        return (f"<Solicitud(id={self.id_solicitud}, usuario={self.id_usuario}, "
                f"estado={self.estado}, dias={self.dias_habiles})>")