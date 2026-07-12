from uuid import UUID
from datetime import date
from sqlalchemy.orm import Session
from entities.usuario import Usuario
from entities.solicitud import Solicitud

DIAS_POR_ANIO = 15  


def crear_usuario(db: Session, nombre: str, email: str, rol: str,
                    fecha_ingreso: date, id_jefe: UUID = None) -> Usuario:
    usuario = Usuario(
        nombre=nombre,
        email=email,
        rol=rol,
        fecha_ingreso=fecha_ingreso,
        id_jefe=id_jefe,
    )
    db.add(usuario)
    db.commit()
    db.refresh(usuario)
    return usuario


def obtener_usuario(db: Session, id_usuario: UUID) -> Usuario:
    return db.query(Usuario).filter(Usuario.id_usuario == id_usuario).first()


def listar_usuarios(db: Session, rol: str = None):
    query = db.query(Usuario).filter(Usuario.activo == True)
    if rol:
        query = query.filter(Usuario.rol == rol)
    return query.all()


def listar_equipo_de_jefe(db: Session, id_jefe: UUID):
    return db.query(Usuario).filter(Usuario.id_jefe == id_jefe, Usuario.activo == True).all()


def actualizar_usuario(db: Session, id_usuario: UUID, id_actor: UUID, **campos) -> Usuario:
    usuario = obtener_usuario(db, id_usuario)
    if not usuario:
        raise ValueError("Usuario no encontrado")
    for campo, valor in campos.items():
        setattr(usuario, campo, valor)
    usuario.id_usuario_edita = id_actor
    db.commit()
    db.refresh(usuario)
    return usuario


def desactivar_usuario(db: Session, id_usuario: UUID, id_actor: UUID) -> Usuario:
    return actualizar_usuario(db, id_usuario, id_actor, activo=False)


def calcular_dias_acumulados(fecha_ingreso: date, hoy: date = None) -> float:
    """
    Calcula días acumulados proporcional al tiempo trabajado.
    No se guarda como campo mutable: siempre se deriva de fecha_ingreso.
    """
    hoy = hoy or date.today()
    dias_trabajados = (hoy - fecha_ingreso).days
    anios_trabajados = dias_trabajados / 365.0
    return round(anios_trabajados * DIAS_POR_ANIO, 2)


def calcular_saldo(db: Session, id_usuario: UUID) -> dict:
    """
    Saldo = días acumulados - días ya CONFIRMADOS por RRHH.
    Se calcula siempre on-the-fly para evitar desincronización.
    """
    usuario = obtener_usuario(db, id_usuario)
    if not usuario:
        raise ValueError("Usuario no encontrado")

    dias_acumulados = calcular_dias_acumulados(usuario.fecha_ingreso)

    dias_tomados = (
        db.query(Solicitud)
        .filter(
            Solicitud.id_usuario == id_usuario,
            Solicitud.estado == "confirmada_rrhh",
        )
        .with_entities(Solicitud.dias_habiles)
        .all()
    )
    total_tomados = sum(d[0] for d in dias_tomados)

    return {
        "id_usuario": id_usuario,
        "dias_acumulados": dias_acumulados,
        "dias_tomados": total_tomados,
        "dias_disponibles": round(dias_acumulados - total_tomados, 2),
    }