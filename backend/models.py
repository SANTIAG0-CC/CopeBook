from sqlalchemy import Column, Integer, String, Table, ForeignKey
from sqlalchemy.orm import relationship
from database import Base

usuario_materia = Table(
    "usuario_materia",
    Base.metadata,
    Column("usuario_id", Integer, ForeignKey("usuarios.id")),
    Column("materia_id", Integer, ForeignKey("materias.id"))
)

class Usuario(Base):
    __tablename__ = "usuarios"

    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String)
    correo = Column(String, unique=True)
    contraseña = Column(String)
    rol = Column(String)

    materias = relationship("Materia", secondary=usuario_materia, back_populates="usuarios")


class Materia(Base):
    __tablename__ = "materias"

    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String, unique=True)

    usuarios = relationship("Usuario", secondary=usuario_materia, back_populates="materias")

class Calificacion(Base):
    __tablename__ = "calificaciones"

    id = Column(Integer, primary_key=True, index=True)
    puntaje = Column(Integer)
    comentario = Column(String)

    tutor_id = Column(Integer, ForeignKey("usuarios.id"))
    estudiante_id = Column(Integer, ForeignKey("usuarios.id"))