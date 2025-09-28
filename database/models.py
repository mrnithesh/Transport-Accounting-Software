import sqlite3
import os
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash

class Database:
    def __init__(self, db_path='transport.db'):
        self.db_path = db_path
        self.init_db()
    
    def init_db(self):
        #Initialize database with schema
        conn = sqlite3.connect(self.db_path)
        with open('database/schema.sql', 'r') as f:
            conn.executescript(f.read())
        conn.commit()
        
        # Create default admin user if it doesn't exist
        existing_admin = conn.execute("SELECT id FROM users WHERE username = 'admin'").fetchone()
        if not existing_admin:
            password_hash = generate_password_hash('admin')
            conn.execute("INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)", 
                        ('admin', password_hash, 'admin'))
            conn.commit()
        
        conn.close()
    
    def get_connection(self):
        #Get database connection
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn
    
    def execute_query(self, query, params=()):
        #Execute a query and return results
        conn = self.get_connection()
        try:
            cursor = conn.execute(query, params)
            if query.strip().upper().startswith('SELECT'):
                return cursor.fetchall()
            else:
                conn.commit()
                return cursor.lastrowid
        finally:
            conn.close()
    
    def get_user_by_username(self, username):
        #Get user by username
        query = "SELECT * FROM users WHERE username = ?"
        result = self.execute_query(query, (username,))
        return result[0] if result else None
    
    def create_user(self, username, password, role='user'):
        #Create a new user
        password_hash = generate_password_hash(password)
        query = "INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)"
        return self.execute_query(query, (username, password_hash, role))
    
    def verify_password(self, username, password):
        #Verify user password
        user = self.get_user_by_username(username)
        if user:
            return check_password_hash(user['password_hash'], password)
        return False
    
    def get_vehicles(self):
        #Get all vehicles
        query = "SELECT * FROM vehicles ORDER BY vehicle_no"
        return self.execute_query(query)
    
    def add_vehicle(self, vehicle_no, model=None, fc_due_date=None, insurance_due_date=None):
        #Add a new vehicle
        query = """INSERT INTO vehicles (vehicle_no, model, fc_due_date, insurance_due_date) 
                   VALUES (?, ?, ?, ?)"""
        return self.execute_query(query, (vehicle_no, model, fc_due_date, insurance_due_date))
    
    def get_trips(self, limit=50):
        #Get recent trips
        query = """SELECT t.*, v.vehicle_no,
                   COALESCE(t.total_booking, 0) as total_booking,
                   COALESCE(t.total_paid, 0) as total_paid,
                   COALESCE(t.total_to_pay, 0) as total_to_pay,
                   COALESCE(t.total_collected, 0) as total_collected,
                   COALESCE(t.total_waiver, 0) as total_waiver,
                   COALESCE(t.total_expenses, 0) as total_expenses,
                   COALESCE(t.profit_loss, 0) as profit_loss
                   FROM trips t 
                   JOIN vehicles v ON t.vehicle_id = v.id 
                   ORDER BY t.trip_date DESC 
                   LIMIT ?"""
        return self.execute_query(query, (limit,))
    
    def get_upcoming_trips(self):
        #Get upcoming trips (today and future dates)
        query = """SELECT t.*, v.vehicle_no,
                   COALESCE(t.total_booking, 0) as total_booking,
                   COALESCE(t.total_paid, 0) as total_paid,
                   COALESCE(t.total_to_pay, 0) as total_to_pay,
                   COALESCE(t.total_collected, 0) as total_collected,
                   COALESCE(t.total_waiver, 0) as total_waiver,
                   COALESCE(t.total_expenses, 0) as total_expenses,
                   COALESCE(t.profit_loss, 0) as profit_loss
                   FROM trips t 
                   JOIN vehicles v ON t.vehicle_id = v.id 
                   WHERE t.trip_date >= date('now')
                   ORDER BY t.trip_date ASC"""
        return self.execute_query(query)
    
    def add_trip(self, vehicle_id, from_location, to_location, trip_date, **kwargs):
        #Add a new trip
        query = """INSERT INTO trips (vehicle_id, from_location, to_location, trip_date, 
                   total_booking, total_paid, total_to_pay, total_collected, total_waiver, 
                   total_expenses, km_start, km_end, diesel_liters, profit_loss) 
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)"""
        
        params = (
            vehicle_id, from_location, to_location, trip_date,
            kwargs.get('total_booking', 0),
            kwargs.get('total_paid', 0),
            kwargs.get('total_to_pay', 0),
            kwargs.get('total_collected', 0),
            kwargs.get('total_waiver', 0),
            kwargs.get('total_expenses', 0),
            kwargs.get('km_start'),
            kwargs.get('km_end'),
            kwargs.get('diesel_liters'),
            kwargs.get('profit_loss', 0)
        )
        return self.execute_query(query, params)
    
    def update_trip(self, trip_id, **kwargs):
        #Update an existing trip with provided fields
        allowed_fields = [
            'vehicle_id', 'from_location', 'to_location', 'trip_date',
            'total_booking', 'total_paid', 'total_to_pay', 'total_collected',
            'total_waiver', 'total_expenses', 'km_start', 'km_end',
            'diesel_liters', 'profit_loss'
        ]
        set_clauses = []
        params = []
        for field in allowed_fields:
            if field in kwargs:
                set_clauses.append(f"{field} = ?")
                params.append(kwargs[field])
        if not set_clauses:
            return 0
        params.append(trip_id)
        query = f"UPDATE trips SET {', '.join(set_clauses)} WHERE id = ?"
        return self.execute_query(query, tuple(params))
    
    def delete_trip(self, trip_id):
        #Delete a trip and its related records
        conn = self.get_connection()
        try:
            conn.execute("DELETE FROM trip_stops WHERE trip_id = ?", (trip_id,))
            conn.execute("DELETE FROM expenses WHERE trip_id = ?", (trip_id,))
            conn.execute("DELETE FROM collections WHERE trip_id = ?", (trip_id,))
            conn.execute("DELETE FROM trips WHERE id = ?", (trip_id,))
            conn.commit()
            return 1
        finally:
            conn.close()
    
    def add_collection_and_update_totals(self, trip_id, amount, collection_mode, reference_no=None, collection_date=None):
        #Insert a collection record and update aggregated totals on the trip.
        #Business rule: payments recorded here are treated as collections against the booking.
        #We increment total_collected and recompute total_to_pay = total_booking - (total_paid + total_collected + total_waiver).
    
        conn = self.get_connection()
        try:
            # Convert amount to float to avoid concatenation error
            amount_float = float(amount) if amount is not None else 0.0
            
            # Insert collection
            conn.execute(
                "INSERT INTO collections (trip_id, collection_mode, amount, reference_no, collection_date) VALUES (?, ?, ?, ?, ?)",
                (trip_id, collection_mode, amount_float, reference_no, collection_date)
            )
            # Fetch current totals
            row = conn.execute(
                "SELECT COALESCE(total_booking,0) as tb, COALESCE(total_paid,0) as tp, COALESCE(total_collected,0) as tc, COALESCE(total_waiver,0) as tw FROM trips WHERE id = ?",
                (trip_id,)
            ).fetchone()
            if not row:
                conn.rollback()
                return 0
            new_total_collected = row[2] + amount_float
            new_total_to_pay = row[0] - (row[1] + new_total_collected + row[3])
            if new_total_to_pay < 0:
                new_total_to_pay = 0
            conn.execute(
                "UPDATE trips SET total_collected = ?, total_to_pay = ? WHERE id = ?",
                (new_total_collected, new_total_to_pay, trip_id)
            )
            conn.commit()
            return 1
        finally:
            conn.close()
    
    def update_vehicle(self, vehicle_id, **kwargs):
        #Update vehicle details
        allowed = ['vehicle_no', 'model', 'fc_due_date', 'insurance_due_date', 'last_service_date', 'status']
        set_parts = []
        params = []
        for key in allowed:
            if key in kwargs:
                set_parts.append(f"{key} = ?")
                params.append(kwargs[key])
        if not set_parts:
            return 0
        params.append(vehicle_id)
        query = f"UPDATE vehicles SET {', '.join(set_parts)} WHERE id = ?"
        return self.execute_query(query, tuple(params))
    
    def delete_vehicle(self, vehicle_id):
        #Delete vehicle only if no trips reference it.
        conn = self.get_connection()
        try:
            exists = conn.execute("SELECT 1 FROM trips WHERE vehicle_id = ? LIMIT 1", (vehicle_id,)).fetchone()
            if exists:
                return 0
            conn.execute("DELETE FROM vehicles WHERE id = ?", (vehicle_id,))
            conn.commit()
            return 1
        finally:
            conn.close()
    
    def get_trip_details(self, trip_id):
        #Get trip with all related data
        # Get trip info
        trip_query = """SELECT t.*, v.vehicle_no 
                       FROM trips t 
                       JOIN vehicles v ON t.vehicle_id = v.id 
                       WHERE t.id = ?"""
        trip = self.execute_query(trip_query, (trip_id,))
        
        if not trip:
            return None
        
        # Get trip stops
        stops_query = "SELECT * FROM trip_stops WHERE trip_id = ?"
        stops = self.execute_query(stops_query, (trip_id,))
        
        # Get expenses
        expenses_query = "SELECT * FROM expenses WHERE trip_id = ?"
        expenses = self.execute_query(expenses_query, (trip_id,))
        
        # Get collections
        collections_query = "SELECT * FROM collections WHERE trip_id = ?"
        collections = self.execute_query(collections_query, (trip_id,))
        
        return {
            'trip': trip[0],
            'stops': stops,
            'expenses': expenses,
            'collections': collections
        }
    
    def get_dashboard_data(self):
        #Get data for dashboard
        # Get vehicle count
        vehicle_count = self.execute_query("SELECT COUNT(*) as count FROM vehicles")[0]['count']
        
        # Get active trips this month
        current_month = datetime.now().strftime('%Y-%m')
        trips_this_month = self.execute_query(
            "SELECT COUNT(*) as count FROM trips WHERE strftime('%Y-%m', trip_date) = ?", 
            (current_month,)
        )[0]['count']
        
        # Get total profit this month
        total_profit = self.execute_query(
            "SELECT COALESCE(SUM(profit_loss), 0) as total FROM trips WHERE strftime('%Y-%m', trip_date) = ?", 
            (current_month,)
        )[0]['total']
        
        # Get vehicles with due dates
        due_vehicles = self.execute_query("""
            SELECT vehicle_no, fc_due_date, insurance_due_date 
            FROM vehicles 
            WHERE fc_due_date <= date('now', '+30 days') 
            OR insurance_due_date <= date('now', '+30 days')
        """)
        
        return {
            'vehicle_count': vehicle_count,
            'trips_this_month': trips_this_month,
            'total_profit': total_profit,
            'due_vehicles': due_vehicles
        }

# Global database instance
db = Database()
