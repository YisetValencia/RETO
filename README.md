# Sistema de Solicitud de Vacaciones

Aplicación web para la gestión del ciclo de vida de las solicitudes de vacaciones de una empresa: el **empleado** solicita, el **jefe** aprueba o rechaza, y **RRHH** confirma la salida final, dejando trazabilidad completa de cada cambio de estado.

- **Backend:** FastAPI + SQLAlchemy + PostgreSQL (Neon)
- **Frontend:** Angular 21 (standalone components) + Bootstrap
- **Link base de datos con la que se trabajo** Neon "DATABASE_URL='postgresql://neondb_owner:npg_CUJ84uSbdklo@ep-mute-waterfall-atci1mbm-pooler.c-9.us-east-1.aws.neon.tech/neondb?sslmode=require&channel_binding=require'" 

---

## Índice

1. [Diseño arquitectónico](#1-diseño-arquitectónico)
2. [Modelo de datos y flujo de estados](#2-modelo-de-datos-y-flujo-de-estados)
3. [Infraestructura propuesta](#3-infraestructura-propuesta)
4. [Tecnologías elegidas y por qué](#4-tecnologías-elegidas-y-por-qué)
5. [Cómo correrlo](#5-cómo-correrlo)
6. [Cómo usé la IA para construirlo](#6-cómo-usé-la-ia-para-construirlo)
7. [Preguntas del reto](#7-preguntas-del-reto)
---

## 1. Diseño arquitectónico

```mermaid
flowchart LR
    subgraph Cliente
        A[Navegador]
    end

    subgraph Frontend["Frontend · Angular 21 (SPA)"]
        B1[Login simulado por rol]
        B2["Módulos: Usuarios / Solicitudes / Festivos / Dashboard"]
        B3["Guards: sesionGuard, rolGuard"]
        B4["Services HTTP + interceptor de auth"]
    end

    subgraph Backend["Backend · FastAPI (REST API)"]
        C1["/usuarios"]
        C2["/solicitudes"]
        C3["/festivos"]
        C4["Capa CRUD (reglas de negocio)"]
    end

    subgraph BD["Base de datos"]
        D1[("PostgreSQL — Neon")]
        D2["Tablas: usuario, solicitud,\nhistorial_solicitud, festivo"]
    end

    A --> B1 --> B4
    B2 --> B4
    B3 --> B2
    B4 -->|HTTP/JSON| C1
    B4 -->|HTTP/JSON| C2
    B4 -->|HTTP/JSON| C3
    C1 --> C4
    C2 --> C4
    C3 --> C4
    C4 -->|SQLAlchemy ORM| D1
    D1 --- D2
```

**Cómo está armada la solución:**

- El **frontend** es una SPA de Angular con arquitectura por capas: `pages` (vistas por módulo), `services` (llamadas HTTP a la API), `layouts` (navbar/sidebar), `guards` (control de acceso por sesión y por rol) y `models` (interfaces TypeScript que reflejan los esquemas del backend).
- El **backend** expone una API REST con FastAPI, organizada en tres capas: `api` (routers + validación con Pydantic), `crud` (reglas de negocio: cálculo de saldos, validación de transiciones de estado) y `entities` (modelos SQLAlchemy). Esta separación permite testear la lógica de negocio sin depender del framework web.
- La **base de datos** es PostgreSQL, con migraciones versionadas vía Alembic. Cada solicitud guarda su historial de transiciones en `historial_solicitud`, por lo que el estado nunca se sobreescribe sin dejar rastro (auditoría completa).
- La autenticación es **simulada**: en el login se elige un usuario existente (rol Empleado, Jefe o RRHH) y el frontend guarda esa sesión en memoria; no hay contraseñas ni JWT reales todavía. Los `guards` de Angular restringen rutas según el rol activo.

---

## 2. Modelo de datos y flujo de estados

### 2.1 Modelo entidad-relación

```mermaid
erDiagram
    USUARIO ||--o{ USUARIO : "es jefe de"
    USUARIO ||--o{ SOLICITUD : "presenta"
    USUARIO ||--o{ HISTORIAL_SOLICITUD : "ejecuta (actor)"
    USUARIO ||--o{ FESTIVO : "registra"
    SOLICITUD ||--o{ HISTORIAL_SOLICITUD : "genera"

    USUARIO {
        uuid id_usuario PK
        string nombre
        string email UK
        string rol "empleado | jefe | rrhh"
        uuid id_jefe FK
        date fecha_ingreso
        bool activo
        datetime fecha_creacion
        datetime fecha_edicion
    }

    SOLICITUD {
        uuid id_solicitud PK
        uuid id_usuario FK
        date fecha_inicio
        date fecha_fin
        int dias_habiles
        string tipo
        text motivo
        string estado "pendiente_jefe | aprobada_jefe | pendiente_rrhh | confirmada_rrhh | rechazada_jefe | rechazada_rrhh"
        text comentario_jefe
        text comentario_rrhh
        uuid id_usuario_crea FK
        datetime fecha_creacion
    }

    HISTORIAL_SOLICITUD {
        uuid id_historial PK
        uuid id_solicitud FK
        string estado_anterior
        string estado_nuevo
        uuid id_actor FK
        text comentario
        datetime fecha_creacion
    }

    FESTIVO {
        uuid id_festivo PK
        date fecha UK
        string descripcion
        uuid id_usuario_crea FK
        datetime fecha_creacion
    }
```

### 2.2 Flujo de estados de una solicitud

Una solicitud avanza siempre en un solo sentido, sin saltos ni retrocesos de estado. Cada transición queda registrada en `historial_solicitud`, junto con el actor que la ejecutó:

```mermaid
stateDiagram-v2
    [*] --> pendiente_jefe: se crea la solicitud

    pendiente_jefe --> aprobada_jefe: el jefe aprueba
    pendiente_jefe --> rechazada_jefe: el jefe rechaza

    aprobada_jefe --> pendiente_rrhh: pasa a revisión de RRHH

    pendiente_rrhh --> confirmada_rrhh: RRHH confirma
    pendiente_rrhh --> rechazada_rrhh: RRHH rechaza

    rechazada_jefe --> [*]
    confirmada_rrhh --> [*]
    rechazada_rrhh --> [*]
```

Los días hábiles de cada solicitud descuentan los festivos registrados en `/festivos`, y el saldo disponible de cada empleado se calcula de forma proporcional a su antigüedad: no se guarda como campo mutable, siempre se deriva de `fecha_ingreso`.

---

## 3. Infraestructura propuesta

Para un entorno productivo real, la propuesta es:

| Componente | Servicio propuesto | Motivo |
|---|---|---|
| Frontend (Angular build estático) | **Vercel** o **Netlify** | Despliegue directo desde Git, CDN global, HTTPS gratis, ideal para SPA estática |
| Backend (FastAPI) | **Render** / **Railway** (o un contenedor en **AWS ECS / Fly.io** si se necesita más control) | Soportan despliegue de contenedores Docker con poco esfuerzo, variables de entorno seguras y auto-restart |
| Base de datos | **Neon (PostgreSQL serverless)** — ya usada en este reto | Postgres administrado, con *branching* de bases de datos para entornos de prueba y escalado a cero en inactividad, cómodo para un MVP |
| Migraciones | **Alembic**, ejecutado como paso de *release* en el pipeline de despliegue del backend | Mantiene el esquema versionado y reproducible |
| CI/CD | **GitHub Actions** | Lint + build del frontend, y despliegue automático a Render/Vercel en cada push a `main` |
| Variables sensibles | Variables de entorno del proveedor (Render/Vercel), nunca en el repo | El `.env` actual es solo para desarrollo local |

Este esquema separa claramente el frontend (estático, servido por CDN) del backend (API con estado), permitiendo escalar cada capa de forma independiente y mantener costos bajos para un proyecto de este tamaño.

---

## 4. Tecnologías elegidas y por qué

La selección tecnológica del proyecto respondió a criterios de idoneidad respecto al problema a resolver, madurez del ecosistema y facilidad con respecto al desarrollo, más que a preferencias personales. A continuación se justifica cada decisión:

**Backend — FastAPI.** Se optó por este framework debido a que incorpora tipado estático mediante Pydantic, lo cual permite validar de forma declarativa los datos de entrada y salida de cada endpoint, reduciendo la probabilidad de errores en tiempo de ejecución. Adicionalmente, FastAPI genera de manera automática documentación interactiva, lo que facilita la verificación del contrato de la API sin necesidad de herramientas externas. Su modelo de ejecución asíncrona resulta apropiado para un servicio de este tamaño, en el que se privilegia la simplicidad del código sobre la necesidad de un framework más robusto orientado a aplicaciones de mayor escala.

**Persistencia — SQLAlchemy y Alembic.** El uso de un ORM maduro como SQLAlchemy se justifica por la naturaleza relacional del dominio existen relaciones jerárquicas entre usuarios (la relación jefe-empleado es una autorreferencia sobre la misma tabla) y una entidad de auditoría (`historial_solicitud`) cuya integridad depende de claves foráneas bien definidas. Alembic se incorporó para gestionar las migraciones de esquema de manera versionada y reproducible, evitando que los cambios en el modelo de datos se apliquen de forma manual o inconsistente entre entornos.

**Base de datos — PostgreSQL sobre Neon.** Se eligió un motor relacional dado que el dominio exige integridad referencial estricta entre usuarios, solicitudes y su historial de estados. Neon se seleccionó como proveedor por tratarse de un servicio de PostgreSQL administrado, lo cual resulta conveniente para un proyecto de este alcance al eliminar la necesidad de aprovisionar o mantener infraestructura de base de datos de forma manual.

**Frontend — Angular 21** Angular se seleccionó por tratarse de un framework opinado que impone una estructura clara al proyecto, lo cual facilita la organización de múltiples módulos funcionales (usuarios, solicitudes, festivos, panel de control) mediante mecanismos declarativos de enrutamiento y guardas de acceso. El uso de componentes *standalone*, disponibles desde versiones recientes del framework, permite prescindir de los módulos tradicionales, simplificando la estructura del código.

**Interfaz — Bootstrap 5.** Estas librerías se emplearon con el fin de reducir el tiempo de implementación de la capa visual, permitiendo que el esfuerzo de desarrollo se concentrara en la lógica de negocio del sistema (control de estados, cálculo de saldos y validaciones), en lugar de en la construcción de un sistema de diseño propio.

---

## 5. Cómo correrlo

### Requisitos previos

- Python 3.11+ instalado (con el lanzador `py` en Windows)
- Node.js 20+ y npm
- El archivo `.env` dentro de `backend/` con la variable `DATABASE_URL` apuntando a la base de datos PostgreSQL (Neon)

### Backend

```bash
cd backend
pip install -r requirements.txt

py main.py
```

> En Linux/Mac, si no se cuenta con el lanzador `py`, el comando equivalente es `python main.py`.

Al ejecutarse, `main.py` crea automáticamente las tablas en la base de datos (si no existen) y siembra tres usuarios de ejemplo (RRHH, Jefe, Empleado). No es necesario ejecutar migraciones de Alembic para levantar el proyecto en desarrollo.

La API queda disponible en `http://127.0.0.1:8000`, con documentación interactiva en `http://127.0.0.1:8000/docs`.

### Frontend

```bash
cd frontend
npm install
npm start
```

La aplicación queda disponible en `http://localhost:4200`. Al entrar, la pantalla de login lista los usuarios existentes (RRHH, Jefe, Empleado) para simular sesión sin contraseña.

> Si el backend corre en otra URL/puerto, actualizar `apiUrl` en `frontend/src/environments/environment.ts` y `environment.development.ts`.

---

## 6. Cómo usé la IA para construirlo

Durante el desarrollo del proyecto se utilizó una herramienta de inteligencia artificial como apoyo complementario al proceso de construcción, sin que esta sustituyera las decisiones técnicas del desarrollador.

Su uso se concentró principalmente en tres frentes:

- **Corrección de inconsistencias menores.** La herramienta fue empleada para identificar y resolver discrepancias puntuales dentro del código, tales como nombres de campos que no coincidían entre capas (entidades, esquemas y componentes del frontend), referencias erróneas en las relaciones del ORM e importaciones incompletas en los componentes de Angular. En todos los casos se trató de correcciones acotadas, sin impacto sobre las decisiones estructurales del proyecto.

- **Generación de ideas.** Ante problemas concretos de diseño, como la manera de representar el historial de una solicitud o la forma de calcular el saldo de días disponibles, se recurrió a la herramienta como fuente adicional de propuestas, las cuales fueron posteriormente evaluadas por el desarrollador(mi persona) antes de incorporarse al proyecto.

- **Comparación de alternativas de diseño.** En diversos puntos del desarrollo se solicitó a la herramienta que expusiera distintas formas de resolver un mismo problema. Por ejemplo, la manera de estructurar las transiciones de estado de una solicitud o de organizar la comunicación entre el frontend y la API, de modo que el desarrollador pudiera contrastar las opciones y determinar cuál resultaba más adecuada para el alcance del proyecto.

En este sentido, la función de la inteligencia artificial fue la de un asistente técnico durante etapas puntuales del desarrollo, mientras que la definición del alcance del sistema, el modelo de datos definitivo y las reglas de negocio (flujo de estados, cálculo de saldos, control de acceso por rol) permanecieron como decisiones del desarrollador.


## 7. Preguntas del reto

**1. ¿Usaste IA? ¿Cuál y para qué exactamente?**

Sí, usé Claude como apoyo, aunque las decisiones de diseño fueron mías. La usé sobre todo para escribir más rápido el código una vez que ya tenía clara la estructura que quería (capas `api`/`crud`/`entities` en el backend, `pages`/`services`/`guards` en el frontend), para que me ayudara a detectar inconsistencias entre archivos, y a veces para pedirle que me mostrara dos o tres formas de resolver algo y así decidir cuál me convenía más.

**2. Un caso donde la IA dio algo mal o incompleto**

En `entities/usuario.py` tuve un problema de import circular entre `usuario.py` y `solicitud.py`, porque ambas entidades necesitaban referenciarse entre sí. Lo que me generó al principio no compilaba: al correr `main.py` me daba error al arrancar. Me di cuenta porque el proyecto simplemente no levantaba. Lo arreglé declarando la relación con `foreign_keys=[Solicitud.id_usuario]` e importando la clase en un solo sentido, en vez de que ambos archivos se importaran mutuamente.

**3. Por qué esta arquitectura y este stack, qué se descartó**

Elegí FastAPI + SQLAlchemy/Alembic + PostgreSQL (Neon) para el backend, y Angular + Bootstrap para el frontend (la justificación completa está en la sección 4 del README). Antes investigué otras opciones, y descarté:

- **Node/Express**: lo conocía, pero preferí FastAPI porque el tipado con Pydantic y la documentación automática me ahorraban tiempo validando la API.
- **MongoDB**: lo descarté porque mi dominio tiene jerarquías (jefe-empleado) e historial de estados que se apoyan bastante en integridad referencial, y un modelo relacional me lo daba más fácil.
- **NgRx**: lo miré un poco, pero no lo conocía bien y no tenía experiencia con esa librería, así que preferí no complicarme con algo nuevo para un proyecto de este tamaño; con servicios de Angular + RxJS me alcanzaba.
- **Otras opciones que salieron en mi investigación** (otros ORMs, otros frameworks de backend): las dejé de lado por lo mismo, porque no las conocía y no quería gastar tiempo del reto aprendiendo herramientas nuevas en vez de usar lo que ya sabía manejar.
- **Autenticación real (JWT/contraseñas)**: la dejé fuera a propósito por tiempo; el login actual (elegir usuario sin contraseña) fue una simplificación consciente, no un olvido.

**4. ¿Cómo garantizas el determinismo (días y estados, sin importar el orden)?**

Esto lo resolví en `crud/solicitud_crud.py`: toda transición de estado pasa por ahí, se valida el estado actual antes de aplicar el cambio, y si la acción no corresponde (por ejemplo, RRHH tratando de confirmar algo que el jefe no aprobó) se lanza un error (`TransicionInvalidaError`). Además, `historial_solicitud` solo permite inserciones, nunca se sobreescribe, así que el estado de una solicitud se puede reconstruir sin depender del orden en que llegaron las peticiones.

Para los días, el saldo no se guarda como un contador que se va restando; se calcula siempre a partir de `fecha_ingreso` menos las solicitudes ya aprobadas o confirmadas. Lo hice así para que una operación fuera de orden, como un rechazo tardío, no deje el saldo desincronizado.

**5. ¿Le pusiste IA al producto en sí?**

No. Lo pensé, pero decidí no meter IA generativa dentro del producto porque es un flujo de aprobación con reglas bastante estrictas, y una IA generativa puede variar su respuesta; me parecía que eso podía introducir inconsistencia justo donde el sistema necesita ser predecible y auditable. Si más adelante decidiera agregarla, la pondría en algo puntual y de bajo riesgo, como sugerir fechas sin conflicto con festivos o con el equipo, siempre como sugerencia y no decidiendo el estado de la solicitud.

**6. Si esto se usara con 200 empleados, ¿qué se rompería?**

Encontré varios puntos que dejé fuera por tiempo:
- El login simulado no serviría en producción; haría falta autenticación real.
- Los listados (`GET /solicitudes/`, `GET /usuarios/`) no tienen paginación, y con 200 empleados esas respuestas crecerían bastante.
- No hay manejo de condiciones de carrera (dos personas de RRHH decidiendo la misma solicitud al mismo tiempo), más allá de la validación de estado.
- No hay notificaciones (correo o push) cuando cambia el estado de una solicitud.
- Faltan índices en columnas que se consultan seguido (`estado`, `id_usuario`, `id_jefe`).

**7. ¿Qué fue lo más difícil y cómo lo resolviste?**

Diseñar el flujo de estados para que no se pudiera saltar un paso sin depender de que el frontend se comportara bien. Lo resolví poniendo toda la validación de transición en el backend, así que aunque alguien llamara directamente a la API sin pasar por el frontend, cualquier transición fuera de orden se rechaza con un error.

**8. Si tuvieras más tiempo, ¿qué le agregarías?**

Autenticación real, notificaciones por correo, paginación y filtros en los listados, un calendario visual de vacaciones del equipo, algunas pruebas automatizadas para los estados y saldos, y componentes de IA.

**9. ¿Cuánto tiempo real te tomó? ¿Qué % hizo la IA?**

Me tomó casi 5 días en total, aunque no fueron días completos de trabajo seguido, porque tenía otras cosas por hacer y tuve que repartir el tiempo entre el reto y esas responsabilidades. La IA me ayudó a escribir más rápido la parte inicial del código y a detectar algunos errores en el camino, pero el modelo de datos, el flujo de estados y las reglas de negocio los pensé yo. Me gustó bastante el proceso de desarrollarlo, aunque siempre toca aprender cosas nuevas sobre la marcha, ya sea de alguna herramienta, de cómo configurar algo, o de resolver un problema que no había visto antes.

**10. Una idea tuya que probaste aunque no te la pidieron**

Construí `historial_solicitud` como una bitácora de cada cambio de estado (quién, cuándo, de qué estado a cuál), aunque el reto no lo pedía explícitamente; con un campo `estado` que se sobreescribe habría bastado. Lo hice porque pensé que un sistema de aprobaciones necesita poder responder quién aprobó algo y cuándo, sin dudas.

**MUCHAS GRACIAS, ESPERO ESTE RETO CUMPLA CON SUS EXPECTATIVAS**