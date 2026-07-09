from flask import jsonify
from app import app
from app import app, db
from app.models import Employee, User, Department
from flask import jsonify, request
from werkzeug.security import generate_password_hash, check_password_hash
from flask_jwt_extended import (
    create_access_token,
    jwt_required,
    get_jwt_identity
)

@app.route("/")
def home():
    return jsonify({
        "message": "Welcome to Employee Management API"
    })
    

@app.route("/employees", methods=["GET"])
def get_employees():

    page = request.args.get("page", 1, type=int)
    per_page = request.args.get("per_page", 5, type=int)

    employees = Employee.query.paginate(
        page=page,
        per_page=per_page,
        error_out=False
    )

    result = []

    for employee in employees.items:
        result.append(employee.to_dict())

    return jsonify(result)


@app.route("/employees", methods=["POST"])
@jwt_required()
def create_employee():

    try:
       
        data = request.get_json()

        if not data:
            return jsonify({
                "error": "Request body must contain JSON data."
            }), 400
        
        current_user = get_jwt_identity()
 
        if "name" not in data:
            return jsonify({
                "error": "Name is required."
            }), 400

        employee = Employee(
            name=data["name"],
            age=data.get("age"),
            department=data.get("department")
        )

        db.session.add(employee)
        db.session.commit()

        return jsonify({
            "message": "Employee created successfully.",
            "employee": employee.to_dict()
        }), 201

    except Exception as e:

        db.session.rollback()

        return jsonify({
            "error": str(e)
        }), 500
    


@app.route("/employees/<int:id>", methods=["GET"])
def get_employee(id):

    employee = Employee.query.get(id)

    if employee is None:
        return jsonify({
            "error": "Employee not found."
        }), 404

    return jsonify(employee.to_dict()), 200

@app.route("/employees/<int:id>", methods=["PUT"])
@jwt_required()
def update_employee(id):

    employee = Employee.query.get(id)

    if employee is None:
        return jsonify({
            "error": "Employee not found."
        }), 404

    data = request.get_json()

    if not data:
        return jsonify({
            "error": "Request body must contain JSON."
        }), 400

    employee.name = data.get("name", employee.name)
    employee.age = data.get("age", employee.age)
    employee.department = data.get("department", employee.department)

    db.session.commit()

    return jsonify({
        "message": "Employee updated successfully.",
        "employee": employee.to_dict()
    }), 200

@app.route("/employees/<int:id>", methods=["DELETE"])
@jwt_required()
def delete_employee(id):

    employee = Employee.query.get(id)

    if employee is None:
        return jsonify({
            "error": "Employee not found."
        }), 404

    db.session.delete(employee)

    db.session.commit()

    return jsonify({
        "message": "Employee deleted successfully."
    }), 200




#Creating the Register Route

@app.route("/register", methods=["POST"])
def register():

    data = request.get_json()

    username = data.get("username")
    password = data.get("password")

    if not username or not password:
        return jsonify({
            "message": "Username and password are required."
        }), 400

    hashed_password = generate_password_hash(password)

    new_user = User(
        username=username,
        password=hashed_password
    )

    db.session.add(new_user)
    db.session.commit()

    return jsonify({
        "message": "User registered successfully."
    }), 201


#Creating login route

@app.route("/login", methods=["POST"])
def login():

    data = request.get_json()

    if not data:
        return jsonify({
            "message": "JSON data is required."
        }), 400

    username = data.get("username")
    password = data.get("password")

    if not username or not password:
        return jsonify({
            "message": "Username and password are required."
        }), 400

    user = User.query.filter_by(username=username).first()

    if not user:
        return jsonify({
            "message": "Invalid username or password."
        }), 401

    if not check_password_hash(user.password, password):
        return jsonify({
            "message": "Invalid username or password."
        }), 401
    
    access_token = create_access_token(identity=user.username)

    return jsonify({
        "message": "Login successful!",
        "access_token": access_token
    }), 200


#Creating Department API 

@app.route("/departments", methods=["POST"])
@jwt_required()
def create_department():

    data = request.get_json()

    if not data:
        return jsonify({
            "message": "JSON data is required."
        }), 400

    name = data.get("name")

    if not name:
        return jsonify({
            "message": "Department name is required."
        }), 400

    existing_department = Department.query.filter_by(name=name).first()

    if existing_department:
        return jsonify({
            "message": "Department already exists."
        }), 409

    department = Department(name=name)

    db.session.add(department)
    db.session.commit()

    return jsonify({
        "message": "Department created successfully.",
        "department": department.to_dict()
    }), 201