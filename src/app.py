"""
This module takes care of starting the API Server, Loading the DB and Adding the endpoints
"""
import os
from flask import Flask, request, jsonify, url_for
from flask_migrate import Migrate
from flask_swagger import swagger
from flask_cors import CORS
from utils import APIException, generate_sitemap
from admin import setup_admin
from models import db, User, Person, Planet, Favorite

app = Flask(__name__)
app.url_map.strict_slashes = False

db_url = os.getenv("DATABASE_URL")
if db_url is not None:
    app.config['SQLALCHEMY_DATABASE_URI'] = db_url.replace(
        "postgres://", "postgresql://")
else:
    app.config['SQLALCHEMY_DATABASE_URI'] = "sqlite:////tmp/test.db"
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

MIGRATE = Migrate(app, db)
db.init_app(app)
CORS(app)
setup_admin(app)

# Handle/serialize errors like a JSON object


@app.errorhandler(APIException)
def handle_invalid_usage(error):
    return jsonify(error.to_dict()), error.status_code

# generate sitemap with all your endpoints


@app.route('/')
def sitemap():
    return generate_sitemap(app)


# ===== PEOPLE ENDPOINTS =====

@app.route('/people', methods=['GET'])
def get_people():
    """Get all people from the database"""
    try:
        people = Person.query.all()
        return jsonify([person.serialize() for person in people]), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/people/<int:people_id>', methods=['GET'])
def get_person(people_id):
    """Get a single person by ID"""
    try:
        person = Person.query.get(people_id)
        if not person:
            raise APIException("Person not found", status_code=404)
        return jsonify(person.serialize()), 200
    except APIException as e:
        return jsonify(e.to_dict()), e.status_code
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ===== PLANETS ENDPOINTS =====

@app.route('/planets', methods=['GET'])
def get_planets():
    """Get all planets from the database"""
    try:
        planets = Planet.query.all()
        return jsonify([planet.serialize() for planet in planets]), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/planets/<int:planet_id>', methods=['GET'])
def get_planet(planet_id):
    """Get a single planet by ID"""
    try:
        planet = Planet.query.get(planet_id)
        if not planet:
            raise APIException("Planet not found", status_code=404)
        return jsonify(planet.serialize()), 200
    except APIException as e:
        return jsonify(e.to_dict()), e.status_code
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ===== USERS ENDPOINTS =====

@app.route('/users', methods=['GET'])
def get_users():
    """Get all users from the database"""
    try:
        users = User.query.all()
        return jsonify([user.serialize() for user in users]), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/users/favorites', methods=['GET'])
def get_user_favorites():
    """Get all favorites for the current user"""
    try:
        # For now, we'll assume the first user is the current user
        # In a real app, this would be determined by authentication
        user = User.query.first()
        if not user:
            raise APIException("No users found", status_code=404)

        favorites = Favorite.query.filter_by(user_id=user.id).all()
        return jsonify([favorite.serialize() for favorite in favorites]), 200
    except APIException as e:
        return jsonify(e.to_dict()), e.status_code
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ===== FAVORITES ENDPOINTS =====

@app.route('/favorite/planet/<int:planet_id>', methods=['POST'])
def add_favorite_planet(planet_id):
    """Add a favorite planet for the current user"""
    try:
        # Check if planet exists
        planet = Planet.query.get(planet_id)
        if not planet:
            raise APIException("Planet not found", status_code=404)

        # Get current user (first user for now)
        user = User.query.first()
        if not user:
            raise APIException("No users found", status_code=404)

        # Check if already favorited
        existing = Favorite.query.filter_by(
            user_id=user.id, planet_id=planet_id).first()
        if existing:
            raise APIException("Planet already in favorites", status_code=400)

        # Add new favorite
        favorite = Favorite(user_id=user.id, planet_id=planet_id)
        db.session.add(favorite)
        db.session.commit()

        return jsonify(favorite.serialize()), 201
    except APIException as e:
        return jsonify(e.to_dict()), e.status_code
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500


@app.route('/favorite/people/<int:people_id>', methods=['POST'])
def add_favorite_person(people_id):
    """Add a favorite person for the current user"""
    try:
        # Check if person exists
        person = Person.query.get(people_id)
        if not person:
            raise APIException("Person not found", status_code=404)

        # Get current user (first user for now)
        user = User.query.first()
        if not user:
            raise APIException("No users found", status_code=404)

        # Check if already favorited
        existing = Favorite.query.filter_by(
            user_id=user.id, person_id=people_id).first()
        if existing:
            raise APIException("Person already in favorites", status_code=400)

        # Add new favorite
        favorite = Favorite(user_id=user.id, person_id=people_id)
        db.session.add(favorite)
        db.session.commit()

        return jsonify(favorite.serialize()), 201
    except APIException as e:
        return jsonify(e.to_dict()), e.status_code
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500


@app.route('/favorite/planet/<int:planet_id>', methods=['DELETE'])
def delete_favorite_planet(planet_id):
    """Delete a favorite planet for the current user"""
    try:
        # Get current user (first user for now)
        user = User.query.first()
        if not user:
            raise APIException("No users found", status_code=404)

        # Find and delete the favorite
        favorite = Favorite.query.filter_by(
            user_id=user.id, planet_id=planet_id).first()
        if not favorite:
            raise APIException("Favorite not found", status_code=404)

        db.session.delete(favorite)
        db.session.commit()

        return jsonify({"message": "Favorite deleted"}), 200
    except APIException as e:
        return jsonify(e.to_dict()), e.status_code
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500


@app.route('/favorite/people/<int:people_id>', methods=['DELETE'])
def delete_favorite_person(people_id):
    """Delete a favorite person for the current user"""
    try:
        # Get current user (first user for now)
        user = User.query.first()
        if not user:
            raise APIException("No users found", status_code=404)

        # Find and delete the favorite
        favorite = Favorite.query.filter_by(
            user_id=user.id, person_id=people_id).first()
        if not favorite:
            raise APIException("Favorite not found", status_code=404)

        db.session.delete(favorite)
        db.session.commit()

        return jsonify({"message": "Favorite deleted"}), 200
    except APIException as e:
        return jsonify(e.to_dict()), e.status_code
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500


# ===== BONUS: CRUD ENDPOINTS FOR PEOPLE =====

@app.route('/people', methods=['POST'])
def create_person():
    """Create a new person"""
    try:
        data = request.get_json()
        if not data or 'name' not in data:
            raise APIException("Name is required", status_code=400)

        person = Person(
            name=data.get('name'),
            height=data.get('height'),
            mass=data.get('mass'),
            hair_color=data.get('hair_color'),
            skin_color=data.get('skin_color'),
            eye_color=data.get('eye_color'),
            birth_year=data.get('birth_year'),
            gender=data.get('gender')
        )
        db.session.add(person)
        db.session.commit()

        return jsonify(person.serialize()), 201
    except APIException as e:
        return jsonify(e.to_dict()), e.status_code
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500


@app.route('/people/<int:people_id>', methods=['PUT'])
def update_person(people_id):
    """Update a person"""
    try:
        person = Person.query.get(people_id)
        if not person:
            raise APIException("Person not found", status_code=404)

        data = request.get_json()
        if data:
            person.name = data.get('name', person.name)
            person.height = data.get('height', person.height)
            person.mass = data.get('mass', person.mass)
            person.hair_color = data.get('hair_color', person.hair_color)
            person.skin_color = data.get('skin_color', person.skin_color)
            person.eye_color = data.get('eye_color', person.eye_color)
            person.birth_year = data.get('birth_year', person.birth_year)
            person.gender = data.get('gender', person.gender)

        db.session.commit()
        return jsonify(person.serialize()), 200
    except APIException as e:
        return jsonify(e.to_dict()), e.status_code
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500


@app.route('/people/<int:people_id>', methods=['DELETE'])
def delete_person(people_id):
    """Delete a person"""
    try:
        person = Person.query.get(people_id)
        if not person:
            raise APIException("Person not found", status_code=404)

        db.session.delete(person)
        db.session.commit()

        return jsonify({"message": "Person deleted"}), 200
    except APIException as e:
        return jsonify(e.to_dict()), e.status_code
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500


# ===== BONUS: CRUD ENDPOINTS FOR PLANETS =====

@app.route('/planets', methods=['POST'])
def create_planet():
    """Create a new planet"""
    try:
        data = request.get_json()
        if not data or 'name' not in data:
            raise APIException("Name is required", status_code=400)

        planet = Planet(
            name=data.get('name'),
            climate=data.get('climate'),
            diameter=data.get('diameter'),
            gravity=data.get('gravity'),
            orbital_period=data.get('orbital_period'),
            population=data.get('population'),
            rotation_period=data.get('rotation_period'),
            surface_water=data.get('surface_water'),
            terrain=data.get('terrain')
        )
        db.session.add(planet)
        db.session.commit()

        return jsonify(planet.serialize()), 201
    except APIException as e:
        return jsonify(e.to_dict()), e.status_code
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500


@app.route('/planets/<int:planet_id>', methods=['PUT'])
def update_planet(planet_id):
    """Update a planet"""
    try:
        planet = Planet.query.get(planet_id)
        if not planet:
            raise APIException("Planet not found", status_code=404)

        data = request.get_json()
        if data:
            planet.name = data.get('name', planet.name)
            planet.climate = data.get('climate', planet.climate)
            planet.diameter = data.get('diameter', planet.diameter)
            planet.gravity = data.get('gravity', planet.gravity)
            planet.orbital_period = data.get(
                'orbital_period', planet.orbital_period)
            planet.population = data.get('population', planet.population)
            planet.rotation_period = data.get(
                'rotation_period', planet.rotation_period)
            planet.surface_water = data.get(
                'surface_water', planet.surface_water)
            planet.terrain = data.get('terrain', planet.terrain)

        db.session.commit()
        return jsonify(planet.serialize()), 200
    except APIException as e:
        return jsonify(e.to_dict()), e.status_code
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500


@app.route('/planets/<int:planet_id>', methods=['DELETE'])
def delete_planet(planet_id):
    """Delete a planet"""
    try:
        planet = Planet.query.get(planet_id)
        if not planet:
            raise APIException("Planet not found", status_code=404)

        db.session.delete(planet)
        db.session.commit()

        return jsonify({"message": "Planet deleted"}), 200
    except APIException as e:
        return jsonify(e.to_dict()), e.status_code
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500


# this only runs if `$ python src/app.py` is executed
if __name__ == '__main__':
    PORT = int(os.environ.get('PORT', 3000))
    app.run(host='0.0.0.0', port=PORT, debug=False)
