from flask import Flask, render_template, request, jsonify, session, redirect, url_for, flash
from werkzeug.security import generate_password_hash, check_password_hash
import os
from database.models import db
from config import Config

app = Flask(__name__)
app.config.from_object(Config)

# Routes
@app.route('/')
def index():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    data = db.get_dashboard_data()
    # Get recent trips for dashboard
    recent_trips = db.get_trips(limit=5)
    data['recent_trips'] = recent_trips
    return render_template('dashboard.html', data=data)

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        if db.verify_password(username, password):
            user = db.get_user_by_username(username)
            session['user_id'] = user['id']
            session['username'] = user['username']
            session['role'] = user['role']
            return redirect(url_for('index'))
        else:
            flash('Invalid username or password', 'error')
    
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    data = db.get_dashboard_data()
    # Get recent trips for dashboard
    recent_trips = db.get_trips(limit=5)
    data['recent_trips'] = recent_trips
    return render_template('dashboard.html', data=data)

@app.route('/vehicles')
def vehicles():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    vehicles = db.get_vehicles()
    return render_template('vehicles.html', vehicles=vehicles)

@app.route('/api/vehicles', methods=['POST'])
def add_vehicle():
    if 'user_id' not in session:
        return jsonify({'error': 'Unauthorized'}), 401
    
    data = request.get_json()
    try:
        vehicle_id = db.add_vehicle(
            vehicle_no=data['vehicle_no'],
            model=data.get('model'),
            fc_due_date=data.get('fc_due_date'),
            insurance_due_date=data.get('insurance_due_date')
        )
        return jsonify({'success': True, 'id': vehicle_id})
    except Exception as e:
        return jsonify({'error': str(e)}), 400

# Vehicle update/delete
@app.route('/api/vehicles/<int:vehicle_id>', methods=['PUT'])
def update_vehicle(vehicle_id):
    if 'user_id' not in session:
        return jsonify({'error': 'Unauthorized'}), 401
    data = request.get_json() or {}
    try:
        db.update_vehicle(vehicle_id, **data)
        return jsonify({'success': True})
    except Exception as e:
        return jsonify({'error': str(e)}), 400

@app.route('/api/vehicles/<int:vehicle_id>', methods=['DELETE'])
def delete_vehicle(vehicle_id):
    if 'user_id' not in session:
        return jsonify({'error': 'Unauthorized'}), 401
    try:
        deleted = db.delete_vehicle(vehicle_id)
        if deleted:
            return jsonify({'success': True})
        return jsonify({'error': 'Vehicle has trips or not found'}), 400
    except Exception as e:
        return jsonify({'error': str(e)}), 400

@app.route('/trips')
def trips():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    # Get upcoming trips (future dates or today)
    upcoming_trips = db.get_upcoming_trips()
    vehicles = db.get_vehicles()
    return render_template('trips.html', trips=upcoming_trips, vehicles=vehicles)

@app.route('/api/trips', methods=['POST'])
def add_trip():
    if 'user_id' not in session:
        return jsonify({'error': 'Unauthorized'}), 401
    
    data = request.get_json()
    try:
        trip_id = db.add_trip(
            vehicle_id=data['vehicle_id'],
            from_location=data['from_location'],
            to_location=data['to_location'],
            trip_date=data['trip_date'],
            total_booking=data.get('total_booking', 0),
            total_paid=data.get('total_paid', 0),
            total_to_pay=data.get('total_to_pay', 0),
            total_collected=data.get('total_collected', 0),
            total_waiver=data.get('total_waiver', 0),
            total_expenses=data.get('total_expenses', 0),
            km_start=data.get('km_start'),
            km_end=data.get('km_end'),
            diesel_liters=data.get('diesel_liters'),
            profit_loss=data.get('profit_loss', 0)
        )
        return jsonify({'success': True, 'id': trip_id})
    except Exception as e:
        return jsonify({'error': str(e)}), 400

# Trip update/delete
@app.route('/api/trips/<int:trip_id>', methods=['PUT'])
def update_trip(trip_id):
    if 'user_id' not in session:
        return jsonify({'error': 'Unauthorized'}), 401
    data = request.get_json() or {}
    try:
        db.update_trip(trip_id, **data)
        return jsonify({'success': True})
    except Exception as e:
        return jsonify({'error': str(e)}), 400

@app.route('/api/trips/<int:trip_id>', methods=['DELETE'])
def delete_trip(trip_id):
    if 'user_id' not in session:
        return jsonify({'error': 'Unauthorized'}), 401
    try:
        deleted = db.delete_trip(trip_id)
        if deleted:
            return jsonify({'success': True})
        return jsonify({'error': 'Trip not found'}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 400

# Trip payment endpoint
@app.route('/api/trips/<int:trip_id>/payment', methods=['POST'])
def add_trip_payment(trip_id):
    if 'user_id' not in session:
        return jsonify({'error': 'Unauthorized'}), 401
    data = request.get_json() or {}
    try:
        amount = float(data.get('amount', 0)) if data.get('amount') is not None else 0
        mode = data.get('payment_mode') or 'Cash'
        ref = data.get('reference_no')
        pdate = data.get('payment_date')
        result = db.add_collection_and_update_totals(trip_id, amount, mode, ref, pdate)
        if result:
            return jsonify({'success': True})
        return jsonify({'error': 'Trip not found'}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 400

@app.route('/reports')
def reports():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    return render_template('reports.html')

@app.route('/maintenance')
def maintenance():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    vehicles = db.get_vehicles()
    return render_template('maintenance.html', vehicles=vehicles)

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
