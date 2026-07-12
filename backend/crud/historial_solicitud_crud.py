from uuid import UUID
from sqlalchemy.orm import Session
from entities.historial_solicitud import HistorialSolicitud


def registrar_historial(db: Session, id_solicitud: UUID, estado_anterior: str,
                            estado_nuevo: str, id_actor: UUID, comentario: str) -> HistorialSolicitud:
    """
    Se llama siempre dentro de la misma transacción que el cambio de
    estado en solicitud_crud, así el estado y su registro de auditoría
    se guardan o fallan juntos (atomicidad).
    """
    historial = HistorialSolicitud(
        id_solicitud=id_solicitud,
        estado_anterior=estado_anterior,
        estado_nuevo=estado_nuevo,
        id_actor=id_actor,
        comentario=comentario,
    )
    db.add(historial)
    return historial


def listar_historial(db: Session, id_solicitud: UUID):
    return (
        db.query(HistorialSolicitud)
        .filter(HistorialSolicitud.id_solicitud == id_solicitud)
        .order_by(HistorialSolicitud.fecha_creacion.asc())
        .all()
    )