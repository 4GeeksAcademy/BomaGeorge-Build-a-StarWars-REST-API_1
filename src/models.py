from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import String, Boolean, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

db = SQLAlchemy()


class User(db.Model):
    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(
        String(120), unique=True, nullable=False)
    password: Mapped[str] = mapped_column(nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean(), nullable=False)

    # Relationships
    favorite_planets: Mapped[list["Favorite"]] = relationship(
        "Favorite", foreign_keys="Favorite.user_id", cascade="all, delete-orphan"
    )

    def serialize(self):
        return {
            "id": self.id,
            "email": self.email,
            # do not serialize the password, its a security breach
        }


class Person(db.Model):
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(250), nullable=False)
    height: Mapped[str] = mapped_column(String(250), nullable=True)
    mass: Mapped[str] = mapped_column(String(250), nullable=True)
    hair_color: Mapped[str] = mapped_column(String(250), nullable=True)
    skin_color: Mapped[str] = mapped_column(String(250), nullable=True)
    eye_color: Mapped[str] = mapped_column(String(250), nullable=True)
    birth_year: Mapped[str] = mapped_column(String(250), nullable=True)
    gender: Mapped[str] = mapped_column(String(250), nullable=True)

    def serialize(self):
        return {
            "id": self.id,
            "name": self.name,
            "height": self.height,
            "mass": self.mass,
            "hair_color": self.hair_color,
            "skin_color": self.skin_color,
            "eye_color": self.eye_color,
            "birth_year": self.birth_year,
            "gender": self.gender,
        }


class Planet(db.Model):
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(250), nullable=False)
    climate: Mapped[str] = mapped_column(String(250), nullable=True)
    diameter: Mapped[str] = mapped_column(String(250), nullable=True)
    gravity: Mapped[str] = mapped_column(String(250), nullable=True)
    orbital_period: Mapped[str] = mapped_column(String(250), nullable=True)
    population: Mapped[str] = mapped_column(String(250), nullable=True)
    rotation_period: Mapped[str] = mapped_column(String(250), nullable=True)
    surface_water: Mapped[str] = mapped_column(String(250), nullable=True)
    terrain: Mapped[str] = mapped_column(String(250), nullable=True)

    def serialize(self):
        return {
            "id": self.id,
            "name": self.name,
            "climate": self.climate,
            "diameter": self.diameter,
            "gravity": self.gravity,
            "orbital_period": self.orbital_period,
            "population": self.population,
            "rotation_period": self.rotation_period,
            "surface_water": self.surface_water,
            "terrain": self.terrain,
        }


class Favorite(db.Model):
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("user.id"), nullable=False)
    person_id: Mapped[int] = mapped_column(
        ForeignKey("person.id"), nullable=True)
    planet_id: Mapped[int] = mapped_column(
        ForeignKey("planet.id"), nullable=True)

    # Relationships
    user: Mapped["User"] = relationship("User")
    person: Mapped["Person"] = relationship("Person")
    planet: Mapped["Planet"] = relationship("Planet")

    def serialize(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "person_id": self.person_id,
            "planet_id": self.planet_id,
        }
