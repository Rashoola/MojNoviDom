from flask import Blueprint, request, jsonify, current_app, url_for, send_from_directory
from itsdangerous import URLSafeSerializer
from werkzeug.utils import secure_filename
import os
import json
from . import db
from .models import *
from .utils import send_approval_email

main = Blueprint('main', __name__, url_prefix='/api')

@main.route('/')
def index():
    return "Welcome to UdomiMe!"

@main.route('/images/<filename>')
def serve_image(filename):
    image_folder = os.path.join(current_app.root_path, 'img')
    return send_from_directory(image_folder, filename)

@main.route('/animals', methods=['GET'])
def list_animals():
    animals = Animal.query.all()
    return jsonify([
        {
            'id': a.id,
            'description': a.description,
            'email': a.email,
            'phone': a.phone,
            'image': url_for('main.serve_image', filename=a.image_url, _external=True),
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
    # Flask will receive multipart/form-data
    data = request.form
    file = request.files.get('image')

    # --- Validate uploaded file ---
    if not file:
        return jsonify({'error': 'Image is required'}), 400

    # Ensure img folder exists
    img_folder = os.path.join(current_app.root_path, 'img')
    os.makedirs(img_folder, exist_ok=True)

    # Save file safely
    filename = secure_filename(file.filename)
    filepath = os.path.join(img_folder, filename)
    file.save(filepath)

    # Store relative or absolute path (recommended: relative)
    image_url = f"{filename}"

    # --- Handle nested species ---
    species_data = json.loads(data['breed'])['species']
    species = Species.query.filter_by(name=species_data['name']).first()
    if not species:
        species = Species(name=species_data['name'])
        db.session.add(species)
        db.session.commit()

    # --- Handle nested breed ---
    breed_data = json.loads(data['breed'])
    breed = Breed.query.filter_by(name=breed_data['name'], species_id=species.id).first()
    if not breed:
        breed = Breed(name=breed_data['name'], species_id=species.id)
        db.session.add(breed)
        db.session.commit()

    # --- Handle location ---
    location_data = json.loads(data['location'])
    location = Location.query.filter_by(name=location_data['name']).first()
    if not location:
        location = Location(name=location_data['name'])
        db.session.add(location)
        db.session.commit()

    # --- Create animal ---
    animal = Animal(
        breed_id=breed.id,
        location_id=location.id,
        neutered=Neutered(int(data['neutered'])),
        origin=Origin(int(data['origin'])),
        status=Status(int(data['status'])),
        description=data['description'],
        email=data['email'],
        phone=data.get('phone'),
        image_url=image_url,  # store the saved path
        approved=False
    )

    db.session.add(animal)
    db.session.commit()

    # Generate signed token
    s = URLSafeSerializer(current_app.config['SECRET_KEY'])
    token = s.dumps(animal.id)
    approve_link = url_for('main.approve_animal', token=token, _external=True)

    # Send email
    send_approval_email(animal.email, approve_link)

    return jsonify({'message': 'Animal created. Check your email to approve the listing.'}), 201

@main.route('/approve/<token>', methods=['GET'])
def approve_animal(token):
    s = URLSafeSerializer(current_app.config['SECRET_KEY'])
    try:
        animal_id = s.loads(token)
    except Exception:
        return jsonify({'error': 'Invalid or expired token'}), 400

    animal = Animal.query.get(animal_id)
    if not animal:
        return jsonify({'error': 'Animal not found'}), 404

    animal.approved = True
    db.session.commit()

    return jsonify({'message': f'Animal with id {animal.id} approved successfully!'})

@main.route('/animals/<int:animal_id>', methods=['DELETE'])
def delete_animal(animal_id):
    # Find the animal by its ID
    animal = Animal.query.get(animal_id)

    if not animal:
        return jsonify({'error': 'Animal not found'}), 404

    try:
        db.session.delete(animal)
        db.session.commit()
        return jsonify({'message': f'Animal with id {animal_id} deleted successfully.'}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Failed to delete animal', 'details': str(e)}), 500

@main.route('/animals/<int:animal_id>/status', methods=['PUT'])
def update_animal_status(animal_id):
    data = request.json
    new_status_value = data.get('status')

    # Ensure status value is provided
    if new_status_value is None:
        return jsonify({'error': 'Status value is required'}), 400

    # Get the animal by ID
    animal = Animal.query.get(animal_id)
    if not animal:
        return jsonify({'error': 'Animal not found'}), 404

    try:
        # Convert the integer to a Status enum
        animal.status = Status(new_status_value)

        db.session.commit()
        return jsonify({
            'message': 'Animal status updated successfully',
            'animal_id': animal.id,
            'new_status': animal.status.name
        }), 200

    except ValueError:
        return jsonify({'error': f'Invalid status value: {new_status_value}'}), 400
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Failed to update status', 'details': str(e)}), 500

@main.route('/animals/search', methods=['GET'])
def search_animals():
    # Get query parameters
    status = request.args.get('status')
    neutered = request.args.get('neutered')
    origin = request.args.get('origin')
    location = request.args.get('location')
    species = request.args.get('species')
    breed = request.args.get('breed')

    # Start building the query
    query = Animal.query.join(Breed).join(Species).join(Location)

    # Apply filters only if the user provided them
    if status:
        try:
            query = query.filter(Animal.status == Status(int(status)))
        except ValueError:
            return jsonify({'error': f'Invalid status value: {status}'}), 400

    if neutered:
        try:
            query = query.filter(Animal.neutered == Neutered(int(neutered)))
        except ValueError:
            return jsonify({'error': f'Invalid neutered value: {neutered}'}), 400

    if origin:
        try:
            query = query.filter(Animal.origin == Origin(int(origin)))
        except ValueError:
            return jsonify({'error': f'Invalid origin value: {origin}'}), 400

    if location:
        query = query.filter(Location.name.ilike(f'%{location}%'))

    if species:
        query = query.filter(Species.name.ilike(f'%{species}%'))

    if breed:
        query = query.filter(Breed.name.ilike(f'%{breed}%'))

    animals = query.all()

    # Return filtered results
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

@main.route('/locations', methods=['GET'])
def list_locations():
    query = request.args.get('q', '', type=str)  # the text user typed

    if query:
        # Filter by locations whose name STARTS with the query (case-insensitive)
        locations = Location.query.filter(
            Location.name.ilike(f"{query}%")
        ).all()
    else:
        # If no query, return all locations
        locations = Location.query.all()

    return jsonify([
        {
            'id': l.id,
            'name': l.name
        } for l in locations
    ])

