from sqlalchemy import UUID, Column, DateTime, String, Text, ForeignKey, func
from sqlalchemy.orm import relationship
from database.config import Base
import uuid


class HistorialSolicitud(Base):
    """
    Bitácora inmutable de cada transición de estado de una solicitud.
    Es la base del determinismo: nunca se sobreescribe el estado sin dejar rastro.
    """
    __tablename__ = 'historial_solicitud'

    id_historial = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    id_solicitud = Column(UUID(as_uuid=True), ForeignKey('solicitud.id_solicitud'), nullable=False)
    estado_anterior = Column(String(30), nullable=True)
    estado_nuevo = Column(String(30), nullable=False)
    id_actor = Column(UUID(as_uuid=True), ForeignKey('usuario.id_usuario'), nullable=False)
    comentario = Column(Text, nullable=True)

    fecha_creacion = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    solicitud = relationship("Solicitud", back_populates="historial")
    actor = relationship("Usuario", foreign_keys=[id_actor])

    def __repr__(self):
        return (f"<HistorialSolicitud(solicitud={self.id_solicitud}, "
                f"{self.estado_anterior}->{self.estado_nuevo}, actor={self.id_actor})>")