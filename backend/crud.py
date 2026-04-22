from sqlalchemy.orm import Session
from models import Usuario, Materia, Calificacion
from sqlalchemy.exc import IntegrityError
# -------------------------
# USUARIOS
# -------------------------

from sqlalchemy.exc import IntegrityError

def crear_usuario(db: Session, nombre, correo, contraseña, rol):
    nuevo_usuario = Usuario(
        nombre=nombre,
        correo=correo,
        contraseña=contraseña,
        rol=rol
    )

    try:
        db.add(nuevo_usuario)
        db.commit()
        db.refresh(nuevo_usuario)
        return nuevo_usuario
    except IntegrityError:
        db.rollback()
        return None


def obtener_usuarios(db: Session):
    return db.query(Usuario).all()


def login(db: Session, correo, contraseña):
    return db.query(Usuario).filter(
        Usuario.correo == correo,
        Usuario.contraseña == contraseña
    ).first()


# -------------------------
# MATERIAS
# -------------------------

def obtener_o_crear_materia(db: Session, nombre):
    materia = db.query(Materia).filter(Materia.nombre == nombre).first()

    if not materia:
        materia = Materia(nombre=nombre)
        db.add(materia)
        db.commit()
        db.refresh(materia)

    return materia


def agregar_materia_a_tutor(db: Session, correo, nombre_materia):
    usuario = db.query(Usuario).filter(Usuario.correo == correo).first()

    if usuario is None or usuario.rol != "tutor":
        return None
    
    materia = obtener_o_crear_materia(db, nombre_materia)

    usuario.materias.append(materia)
    db.commit()

    return usuario




def buscar_tutores_por_materia(db: Session, nombre_materia):
    materia = db.query(Materia).filter(Materia.nombre == nombre_materia).first()

    if not materia:
        return []

    return [u for u in materia.usuarios if u.rol == "tutor"]


from models import Calificacion

def crear_calificacion(db, correo_estudiante, correo_tutor, puntaje, comentario):
    estudiante = db.query(Usuario).filter(Usuario.correo == correo_estudiante).first()
    tutor = db.query(Usuario).filter(Usuario.correo == correo_tutor).first()

    if not estudiante or not tutor:
        return None

    if tutor.rol != "tutor":
        return None

    calificacion = Calificacion(
        puntaje=puntaje,
        comentario=comentario,
        tutor_id=tutor.id,
        estudiante_id=estudiante.id
    )

    db.add(calificacion)
    db.commit()
    db.refresh(calificacion)

    return calificacion


def obtener_calificaciones_tutor(db, correo_tutor):
    tutor = db.query(Usuario).filter(Usuario.correo == correo_tutor).first()

    if not tutor:
        return []

    return db.query(Calificacion).filter(Calificacion.tutor_id == tutor.id).all()


def ranking_tutores(db):
    tutores = db.query(Usuario).filter(Usuario.rol == "tutor").all()

    resultado = []

    for tutor in tutores:
        calificaciones = db.query(Calificacion).filter(Calificacion.tutor_id == tutor.id).all()

        if calificaciones:
            promedio = sum(c.puntaje for c in calificaciones) / len(calificaciones)
        else:
            promedio = 0

        resultado.append({
            "nombre": tutor.nombre,
            "correo": tutor.correo,
            "promedio": round(promedio, 2),
            "total_calificaciones": len(calificaciones)
        })

    resultado.sort(key=lambda x: x["promedio"], reverse=True)

    return resultado