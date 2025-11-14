from . import db
from enum import Enum
from datetime import datetime
from sqlalchemy import Enum as SqlEnum
from sqlalchemy.orm import relationship


# ---------------- Enums ---------------- #
class Neutered(Enum):
    YES = 0
    NO = 1
    MAYBE = 2


class Origin(Enum):
    FOUND = 0
    HOMEGROWN = 1


class Status(Enum):
    LOST = 0
    FOUND = 1
    FOR_ADOPTION = 2
    RETURNED = 3
    ADOPTED = 4


# ---------------- Models ---------------- #
class Species(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), unique=True, nullable=False)


class Breed(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), unique=True, nullable=False)
    species_id = db.Column(db.Integer, db.ForeignKey('species.id'), nullable=False)

    species = relationship('Species', backref='breeds')


class Location(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)


class Animal(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    breed_id = db.Column(db.Integer, db.ForeignKey('breed.id'), nullable=False)
    location_id = db.Column(db.Integer, db.ForeignKey('location.id'), nullable=False)

    breed = relationship('Breed', backref='animals')
    location = relationship('Location', backref='animals')

    origin = db.Column(SqlEnum(Origin), nullable=False)
    neutered = db.Column(SqlEnum(Neutered), nullable=False)
    status = db.Column(SqlEnum(Status), nullable=False)

    description = db.Column(db.Text, nullable=False)
    email = db.Column(db.String(100), nullable=False)
    phone = db.Column(db.String(20), nullable=False)
    image_url = db.Column(db.String(200), nullable=False)
    approved = db.Column(db.Boolean, default=False, nullable=False)
    reported = db.Column(db.Boolean, default=False, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.now, nullable=False)

