from flask import Blueprint, request, jsonify
from . import db
from .models import *

main = Blueprint('main', __name__, url_prefix='/api')

@main.route('/')
def index():
    return "Welcome to UdomiMe!"

@main.route('/animals', methods=['GET'])
def list_animals():
    animals = Animal.query.all()
    return jsonify([
        {
            'id': a.id,
            'description': a.description,
            'email': a.email,
            'phone': a.phone,
            'image_url': a.image_url,
            'neutered': a.neutered.name,
            'origin': a.origin.name,
            'status': a.status.name,
            'breed': {
                'id': a.breed.id,
                'name': a.breed.name,
                'species': {
                    'id': a.breed.species.id,
                    'name': a.breed.species.name
                }
            },
            'location': {
                'id': a.location.id,
                'name': a.location.name
            }
        } for a in animals
    ])


@main.route('/animals', methods=['POST'])
def create_animal():
    data = request.json

    # --- Handle nested species ---
    species_data = data['breed']['species']
    species = Species.query.filter_by(name=species_data['name']).first()
    if not species:
        species = Species(name=species_data['name'])
        db.session.add(species)
        db.session.commit()

    # --- Handle nested breed ---
    breed_data = data['breed']
    breed = Breed.query.filter_by(name=breed_data['name'], species_id=species.id).first()
    if not breed:
        breed = Breed(name=breed_data['name'], species_id=species.id)
        db.session.add(breed)
        db.session.commit()

    # --- Handle nested location ---
    location_data = data['location']
    location = Location.query.filter_by(name=location_data['name']).first()
    if not location:
        location = Location(name=location_data['name'])
        db.session.add(location)
        db.session.commit()

    # --- Create animal ---
    animal = Animal(
        breed_id=breed.id,
        location_id=location.id,
        neutered=Neutered(data['neutered']),
        origin=Origin(data['origin']),
        status=Status(data['status']),
        description=data['description'],
        email=data['email'],
        phone=data.get('phone'),
        image_url=data.get('image_url')
    )

    db.session.add(animal)
    db.session.commit()
    return jsonify({'id': animal.id}), 201


