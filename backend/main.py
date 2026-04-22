from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from fastapi import HTTPException

from database import SessionLocal, engine, Base
import models, crud


app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# crear tablas
Base.metadata.create_all(bind=engine)


# conexión a BD
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.get("/")
def inicio():
    return {"mensaje": "CopeBook con base de datos 🚀"}

# REGISTRO
@app.post("/registro")
def registro(nombre: str, correo: str, contraseña: str, rol: str, db: Session = Depends(get_db)):
    usuario = crud.crear_usuario(db, nombre, correo, contraseña, rol)

    if not usuario:
        raise HTTPException(status_code=400, detail="El correo ya está registrado")

    return usuario
# VER USUARIOS
@app.get("/usuarios")
def ver_usuarios(db: Session = Depends(get_db)):
    return crud.obtener_usuarios(db)

# LOGIN
@app.post("/login")
def iniciar_sesion(correo: str, contraseña: str, db: Session = Depends(get_db)):
    user = crud.login(db, correo, contraseña)
    if user:
        return {"mensaje": "Login correcto"}
    return {"error": "Credenciales incorrectas"}

# AGREGAR MATERIA A TUTOR
@app.post("/agregar_materia")
def agregar_materia(correo: str, materia: str, db: Session = Depends(get_db)):
    user = crud.agregar_materia_a_tutor(db, correo, materia)
    if user:
        return {"mensaje": "Materia agregada"}
    return {"error": "No es tutor o no existe"}

# BUSCAR TUTORES POR MATERIA
@app.get("/buscar")
def buscar(materia: str, db: Session = Depends(get_db)):
    return crud.buscar_tutores_por_materia(db, materia)

# CALIFICAR TUTOR
@app.post("/calificar")
def calificar(
    correo_estudiante: str,
    correo_tutor: str,
    puntaje: int,
    comentario: str,
    db: Session = Depends(get_db)
):
    calificacion = crud.crear_calificacion(db, correo_estudiante, correo_tutor, puntaje, comentario)

    if calificacion:
        return {"mensaje": "Calificación guardada"}
    return {"error": "No se pudo calificar"}


# VER CALIFICACIONES DE UN TUTOR
@app.get("/calificaciones")
def ver_calificaciones(correo_tutor: str, db: Session = Depends(get_db)):
    return crud.obtener_calificaciones_tutor(db, correo_tutor)


@app.get("/ranking")
def ver_ranking(db: Session = Depends(get_db)):
    return crud.ranking_tutores(db)