from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from werkzeug.security import generate_password_hash, check_password_hash
from database.db import get_db_connection

auth = Blueprint('auth', __name__)


@auth.route('/register', methods=['GET', 'POST'])
def register():

    if request.method == 'POST':

        # Common user information
        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip().lower()
        phone = request.form.get('phone', '').strip()
        password = request.form.get('password', '')
        role = request.form.get('role', '')

        # Role-specific information
        organization_name = request.form.get('organization_name', '').strip()
        organization_type = request.form.get('organization_type', '').strip()

        date_of_birth = request.form.get('date_of_birth') or None

        company_name = request.form.get('company_name', '').strip()
        company_type = request.form.get('company_type', '').strip()
        contact_person = request.form.get('contact_person', '').strip()

        # Basic validation
        if not name or not email or not password:
            flash('Please fill in all required fields.', 'error')
            return redirect(url_for('auth.register'))

        if role not in ['organizer', 'participant', 'sponsor']:
            flash('Please select a valid role.', 'error')
            return redirect(url_for('auth.register'))

        if len(password) < 8:
            flash('Password must contain at least 8 characters.', 'error')
            return redirect(url_for('auth.register'))

        if role == 'organizer' and not organization_name:
            flash('Organization name is required.', 'error')
            return redirect(url_for('auth.register'))

        if role == 'sponsor' and not company_name:
            flash('Company name is required.', 'error')
            return redirect(url_for('auth.register'))

        # Hash the password
        hashed_password = generate_password_hash(password)

        connection = None
        cursor = None

        try:
            connection = get_db_connection()
            cursor = connection.cursor()

            # Insert common user information
            sql = """
                INSERT INTO users
                (name, email, phone, password)
                VALUES (%s, %s, %s, %s)
            """

            cursor.execute(sql, (
                name,
                email,
                phone or None,
                hashed_password
            ))

            # Get the newly created user ID
            user_id = cursor.lastrowid

            # Insert role-specific information
            if role == 'organizer':

                cursor.execute("""
                    INSERT INTO organizer
                    (user_id, organization_name, organization_type)
                    VALUES (%s, %s, %s)
                """, (
                    user_id,
                    organization_name,
                    organization_type or None
                ))

            elif role == 'participant':

                cursor.execute("""
                    INSERT INTO participant
                    (user_id, date_of_birth)
                    VALUES (%s, %s)
                """, (
                    user_id,
                    date_of_birth
                ))

            elif role == 'sponsor':

                cursor.execute("""
                    INSERT INTO sponsor
                    (user_id, company_name, company_type, contact_person)
                    VALUES (%s, %s, %s, %s)
                """, (
                    user_id,
                    company_name,
                    company_type or None,
                    contact_person or None
                ))

            # Save both inserts together
            connection.commit()

            flash('Registration successful! You can now log in.', 'success')

        except Exception as e:

            if connection:
                connection.rollback()

            print("Registration error:", e)

            if 'Duplicate entry' in str(e):
                flash('This email is already registered.', 'error')
            else:
                flash('Registration failed. Please try again.', 'error')

        finally:

            if cursor:
                cursor.close()

            if connection and connection.is_connected():
                connection.close()

        return redirect(url_for('auth.register'))

    return render_template('register.html')





#########

@auth.route('/login', methods=['GET', 'POST'])
def login():

    if request.method == 'POST':

        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')

        connection = None
        cursor = None

        try:
            connection = get_db_connection()
            cursor = connection.cursor()

            # Find user and their role-specific information
            sql = """
                SELECT
                    u.user_id,
                    u.name,
                    u.email,
                    u.password,
                    o.organizer_id,
                    p.participant_id,
                    s.sponsor_id
                FROM users u
                LEFT JOIN organizer o ON u.user_id = o.user_id
                LEFT JOIN participant p ON u.user_id = p.user_id
                LEFT JOIN sponsor s ON u.user_id = s.user_id
                WHERE u.email = %s
            """

            cursor.execute(sql, (email,))
            user = cursor.fetchone()

            if user and check_password_hash(user[3], password):

                # Identify the user's role
                if user[4] is not None:
                    role = 'organizer'
                    role_id = user[4]

                elif user[5] is not None:
                    role = 'participant'
                    role_id = user[5]

                elif user[6] is not None:
                    role = 'sponsor'
                    role_id = user[6]

                else:
                    flash('User role not found.', 'error')
                    return redirect(url_for('auth.login'))

                # Store login information in session
                session.clear()
                session['user_id'] = user[0]
                session['name'] = user[1]
                session['role'] = role
                session['role_id'] = role_id

                # Redirect according to role
                if role == 'organizer':
                    return redirect('/organizer/dashboard')

                elif role == 'participant':
                    return redirect('/participant/dashboard')

                else:
                    return redirect('/sponsor/dashboard')

            else:
                flash('Invalid email or password.', 'error')

        except Exception as e:
            print("Login error:", e)
            flash('Something went wrong. Please try again.', 'error')

        finally:
            if cursor:
                cursor.close()

            if connection and connection.is_connected():
                connection.close()

    return render_template('login.html')


@auth.route('/logout')
def logout():

    session.clear()

    flash('You have been logged out.', 'success')

    return redirect(url_for('auth.login'))


