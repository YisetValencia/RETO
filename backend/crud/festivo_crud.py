from datetime import date, timedelta
from sqlalchemy.orm import Session
from entities.festivo import Festivo


def crear_festivo(db: Session, fecha: date, descripcion: str, id_usuario_crea) -> Festivo:
    festivo = Festivo(fecha=fecha, descripcion=descripcion, id_usuario_crea=id_usuario_crea)
    db.add(festivo)
    db.commit()
    db.refresh(festivo)
    return festivo


def listar_festivos(db: Session, anio: int = None):
    query = db.query(Festivo)
    if anio:
        query = query.filter(
            Festivo.fecha >= date(anio, 1, 1),
            Festivo.fecha <= date(anio, 12, 31),
        )
    return query.all()


def calcular_dias_habiles(db: Session, fecha_inicio: date, fecha_fin: date) -> int:
    """
    Calcula días hábiles entre dos fechas (inclusive), excluyendo
    fines de semana y festivos colombianos registrados en BD.
    Única fuente de verdad para este cálculo: nunca se recibe
    dias_habiles directamente desde el usuario/front.
    """
    festivos = {f.fecha for f in db.query(Festivo.fecha).all()}

    dias = 0
    actual = fecha_inicio
    while actual <= fecha_fin:
        es_fin_de_semana = actual.weekday() >= 5  
        es_festivo = actual in festivos
        if not es_fin_de_semana and not es_festivo:
            dias += 1
        actual += timedelta(days=1)

    return dias