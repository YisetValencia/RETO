from sqlalchemy import UUID, Column, DateTime, String, Date, ForeignKey, func
from sqlalchemy.orm import relationship
from database.config import Base
import uuid


class Festivo(Base):
    """
    Representa un festivo colombiano usado para el cálculo de días hábiles.
    """
    __tablename__ = 'festivo'

    id_festivo = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    fecha = Column(Date, nullable=False, unique=True)
    descripcion = Column(String(150), nullable=False)

    id_usuario_crea = Column(UUID(as_uuid=True), ForeignKey('usuario.id_usuario'), nullable=True)
    fecha_creacion = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    usuario_crea = relationship("Usuario", foreign_keys=[id_usuario_crea])

    def __repr__(self):
        return f"<Festivo(fecha={self.fecha}, descripcion={self.descripcion})>"