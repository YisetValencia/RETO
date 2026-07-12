import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from datetime import date

from database.config import create_tables, SessionLocal
from entities.usuario import Usuario

from api import (
    usuarios,
    solicitudes,
    festivos,
)

app = FastAPI(
    title="Sistema de Solicitud de Vacaciones",
    description="API REST para la gestión de solicitudes de vacaciones.",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:4200",
        "http://127.0.0.1:4200",
        "http://localhost:4201",
        "http://127.0.0.1:4201",
        "https://tu-proyecto.vercel.app",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(usuarios.router)
app.include_router(solicitudes.router)
app.include_router(festivos.router)


def seed_users():
    db = SessionLocal()
    try:
        existe = db.query(Usuario).filter(Usuario.activo == True).first()
        if not existe:
            rrhh = Usuario(
                nombre="RRHH Admin",
                email="rrhh@example.com",
                rol="rrhh",
                fecha_ingreso=date(2022, 1, 1),
            )
            jefe = Usuario(
                nombre="Jefe Pablo",
                email="jefe@example.com",
                rol="jefe",
                fecha_ingreso=date(2022, 6, 1),
            )
            empleado = Usuario(
                nombre="Empleado Ana",
                email="ana@example.com",
                rol="empleado",
                fecha_ingreso=date(2023, 1, 15),
                id_jefe=jefe.id_usuario,
            )
            db.add_all([rrhh, jefe, empleado])
            db.commit()
    finally:
        db.close()


@app.on_event("startup")
async def startup_event():
    """Se ejecuta al iniciar la aplicación."""
    print("=" * 50)
    print("Iniciando Sistema de Solicitud de Vacaciones")
    print("Configurando base de datos...")
    create_tables()
    seed_users()
    print("Base de datos lista.")
    print("Documentación disponible en:")
    print("http://127.0.0.1:8000/docs")
    print("=" * 50)


@app.get("/", tags=["Inicio"])
async def root():
    return {
        "mensaje": "Bienvenido al Sistema de Solicitud de Vacaciones",
        "version": "1.0.0",
        "documentacion": "/docs",
        "redoc": "/redoc",
        "endpoints": {
            "usuarios": "/usuarios",
            "solicitudes": "/solicitudes",
            "festivos": "/festivos",
            "historial": "/historial",
        },
    }


def main():
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info",
    )


if __name__ == "__main__":
    main()