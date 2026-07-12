from uuid import UUID
from sqlalchemy.orm import Session
from entities.solicitud import Solicitud
from entities.usuario import Usuario
from crud.festivo_crud import calcular_dias_habiles
from crud.usuario_crud import calcular_saldo
from crud.historial_solicitud_crud import registrar_historial


class TransicionInvalidaError(Exception):
    """Se lanza cuando se intenta una transición de estado no permitida."""
    pass


class SaldoInsuficienteError(Exception):
    """Se lanza cuando el empleado no tiene días suficientes."""
    pass


TRANSICIONES_VALIDAS = {
    "pendiente_jefe": {"aprobada_jefe", "rechazada_jefe"},
    "aprobada_jefe": {"pendiente_rrhh"}, 
    "pendiente_rrhh": {"confirmada_rrhh", "rechazada_rrhh"},
}


def _validar_transicion(estado_actual: str, estado_nuevo: str):
    permitidos = TRANSICIONES_VALIDAS.get(estado_actual, set())
    if estado_nuevo not in permitidos:
        raise TransicionInvalidaError(
            f"No se puede pasar de '{estado_actual}' a '{estado_nuevo}'"
        )


def crear_solicitud(db: Session, id_usuario: UUID, fecha_inicio, fecha_fin,
                        tipo: str, motivo: str = None) -> Solicitud:
    if fecha_fin < fecha_inicio:
        raise ValueError("fecha_fin no puede ser anterior a fecha_inicio")

    dias_habiles = calcular_dias_habiles(db, fecha_inicio, fecha_fin)

    saldo = calcular_saldo(db, id_usuario)
    if dias_habiles > saldo["dias_disponibles"]:
        raise SaldoInsuficienteError(
            f"Saldo insuficiente: solicita {dias_habiles} días, "
            f"disponibles {saldo['dias_disponibles']}"
        )

    solicitud = Solicitud(
        id_usuario=id_usuario,
        fecha_inicio=fecha_inicio,
        fecha_fin=fecha_fin,
        dias_habiles=dias_habiles,
        tipo=tipo,
        motivo=motivo,
        estado="pendiente_jefe",
        id_usuario_crea=id_usuario,
    )
    db.add(solicitud)
    db.flush()  # obtener id_solicitud antes del commit

    registrar_historial(db, solicitud.id_solicitud, None, "pendiente_jefe",
                            id_usuario, "Solicitud creada")

    db.commit()
    db.refresh(solicitud)
    return solicitud


def obtener_solicitud(db: Session, id_solicitud: UUID) -> Solicitud:
    return (
        db.query(Solicitud)
        .filter(Solicitud.id_solicitud == id_solicitud)
        .with_for_update()  
        .first()
    )


def decidir_jefe(db: Session, id_solicitud: UUID, accion: str,
                    comentario: str, id_actor: UUID) -> Solicitud:
    """
    Usa bloqueo de fila (with_for_update) para garantizar que dos
    decisiones simultáneas no produzcan estados inconsistentes.
    """
    if accion not in ("Aprobar", "Rechazar"):
        raise ValueError("accion debe ser 'Aprobar' o 'Rechazar'")

    solicitud = obtener_solicitud(db, id_solicitud)
    if not solicitud:
        raise ValueError("Solicitud no encontrada")

    estado_anterior = solicitud.estado
    estado_nuevo = "aprobada_jefe" if accion == "Aprobar" else "rechazada_jefe"
    _validar_transicion(estado_anterior, estado_nuevo)

    solicitud.estado = estado_nuevo
    solicitud.comentario_jefe = comentario
    solicitud.id_usuario_edita = id_actor

    registrar_historial(db, solicitud.id_solicitud, estado_anterior,
                            estado_nuevo, id_actor, comentario)

    if estado_nuevo == "aprobada_jefe":
        estado_previo = solicitud.estado
        solicitud.estado = "pendiente_rrhh"
        registrar_historial(db, solicitud.id_solicitud, estado_previo,
                                "pendiente_rrhh", id_actor,
                                "Pasa automáticamente a revisión de RRHH")

    db.commit()
    db.refresh(solicitud)
    return solicitud


def decidir_rrhh(db: Session, id_solicitud: UUID, accion: str,
                    comentario: str, id_actor: UUID) -> Solicitud:
    """
    accion: 'Confirmar' | 'Rechazar'
    """
    if accion not in ("Confirmar", "Rechazar"):
        raise ValueError("accion debe ser 'Confirmar' o 'Rechazar'")

    solicitud = obtener_solicitud(db, id_solicitud)
    if not solicitud:
        raise ValueError("Solicitud no encontrada")

    estado_anterior = solicitud.estado
    estado_nuevo = "confirmada_rrhh" if accion == "Confirmar" else "rechazada_rrhh"
    _validar_transicion(estado_anterior, estado_nuevo)

    if estado_nuevo == "confirmada_rrhh":
        saldo = calcular_saldo(db, solicitud.id_usuario)
        if solicitud.dias_habiles > saldo["dias_disponibles"]:
            raise SaldoInsuficienteError("Saldo insuficiente al momento de confirmar")

    solicitud.estado = estado_nuevo
    solicitud.comentario_rrhh = comentario
    solicitud.id_usuario_edita = id_actor

    registrar_historial(db, solicitud.id_solicitud, estado_anterior,
                            estado_nuevo, id_actor, comentario)

    db.commit()
    db.refresh(solicitud)
    return solicitud


def listar_solicitudes_por_usuario(db: Session, id_usuario: UUID):
    return db.query(Solicitud).filter(Solicitud.id_usuario == id_usuario).all()


def listar_pendientes_jefe(db: Session, id_jefe: UUID):
    return (
        db.query(Solicitud)
        .join(Usuario, Solicitud.id_usuario == Usuario.id_usuario)
        .filter(Usuario.id_jefe == id_jefe, Solicitud.estado == "pendiente_jefe")
        .all()
    )


def listar_pendientes_rrhh(db: Session):
    return db.query(Solicitud).filter(Solicitud.estado == "pendiente_rrhh").all()


def listar_todas(db: Session):
    return db.query(Solicitud).order_by(Solicitud.fecha_creacion.desc()).all()