from collections import defaultdict

from flask import abort, render_template, url_for, flash, redirect, request

from todo_project import app, db, bcrypt

# Import the forms
from todo_project.forms import (LoginForm, RegistrationForm, UpdateUserInfoForm, 
                                UpdateUserPassword, TaskForm, UpdateTaskForm,
                                EmptyForm)

# Import the Models
from todo_project.models import User, Task

# Import 
from flask_login import login_required, current_user, login_user, logout_user


failed_login_attempts = defaultdict(int)


def audit_log(event, level='info', **details):
    safe_details = ' '.join(f'{key}={value}' for key, value in details.items())
    message = f'event={event} ip={request.remote_addr} {safe_details}'.strip()
    getattr(app.logger, level)(message)


def safe_redirect_target(target):
    return target if target and target.startswith('/') and not target.startswith('//') else None


@app.errorhandler(404)
def error_404(error):
    return (render_template('errors/404.html'), 404)

@app.errorhandler(403)
def error_403(error):
    return (render_template('errors/403.html'), 403)

@app.errorhandler(500)
def error_500(error):
    return (render_template('errors/500.html'), 500)


@app.route("/")
@app.route("/about")
def about():
    return render_template('about.html', title='About')


@app.route("/login", methods=['POST', 'GET'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('all_tasks'))

    form = LoginForm()
    # After you submit the form
    if form.validate_on_submit():
        user = User.query.filter_by(username=form.username.data).first()
        # Check if the user exists and the password is valid
        if user and bcrypt.check_password_hash(user.password, form.password.data):
            login_user(user)
            failed_login_attempts[request.remote_addr] = 0
            audit_log('auth_success', username=user.username)
            flash('Login Successful', 'success')
            next_page = safe_redirect_target(request.args.get('next'))
            return redirect(next_page or url_for('all_tasks'))
        else:
            failed_login_attempts[request.remote_addr] += 1
            audit_log(
                'auth_failure',
                level='warning',
                username=form.username.data,
                attempts=failed_login_attempts[request.remote_addr]
            )
            if failed_login_attempts[request.remote_addr] >= 5:
                audit_log(
                    'possible_bruteforce',
                    level='warning',
                    username=form.username.data,
                    attempts=failed_login_attempts[request.remote_addr]
                )
            flash('Login Unsuccessful. Please check Username Or Password', 'danger')
    
    return render_template('login.html', title='Login', form=form)
    

@app.route("/logout")
@login_required
def logout():
    audit_log('logout', user_id=current_user.id, username=current_user.username)
    logout_user()
    return redirect(url_for('login'))


@app.route("/register", methods=['POST', 'GET'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('all_tasks'))

    form = RegistrationForm()
    if form.validate_on_submit():
        hashed_password = bcrypt.generate_password_hash(form.password.data).decode('utf-8')
        user = User(username=form.username.data, password=hashed_password)
        db.session.add(user)
        db.session.commit()
        audit_log('user_registered', user_id=user.id, username=user.username)
        flash(f'Account Created For {form.username.data}', 'success')
        return redirect(url_for('login'))

    return render_template('register.html', title='Register', form=form)


@app.route("/all_tasks")
@login_required
def all_tasks():
    search_term = request.args.get('q', '').strip()
    task_query = Task.query.filter_by(user_id=current_user.id).order_by(Task.date_posted.desc())
    if search_term:
        task_query = task_query.filter(Task.content.ilike(f'%{search_term}%'))
        audit_log('task_search', user_id=current_user.id, query=search_term)
    tasks = task_query.all()
    return render_template(
        'all_tasks.html',
        title='All Tasks',
        tasks=tasks,
        search_term=search_term,
        delete_form=EmptyForm()
    )


@app.route("/add_task", methods=['POST', 'GET'])
@login_required
def add_task():
    form = TaskForm()
    if form.validate_on_submit():
        task = Task(content=form.task_name.data, author=current_user)
        db.session.add(task)
        db.session.commit()
        audit_log('task_created', user_id=current_user.id, task_id=task.id)
        flash('Task Created', 'success')
        return redirect(url_for('add_task'))
    return render_template('add_task.html', form=form, title='Add Task')


@app.route("/all_tasks/<int:task_id>/update_task", methods=['GET', 'POST'])
@login_required
def update_task(task_id):
    task = db.get_or_404(Task, task_id)
    if task.author != current_user:
        audit_log('task_update_forbidden', level='warning', user_id=current_user.id, task_id=task.id)
        abort(403)
    form = UpdateTaskForm()
    if form.validate_on_submit():
        if form.task_name.data != task.content:
            task.content = form.task_name.data
            db.session.commit()
            audit_log('task_updated', user_id=current_user.id, task_id=task.id)
            flash('Task Updated', 'success')
            return redirect(url_for('all_tasks'))
        else:
            flash('No Changes Made', 'warning')
            return redirect(url_for('all_tasks'))
    elif request.method == 'GET':
        form.task_name.data = task.content
    return render_template('add_task.html', title='Update Task', form=form)


@app.route("/all_tasks/<int:task_id>/delete_task", methods=['POST'])
@login_required
def delete_task(task_id):
    task = db.get_or_404(Task, task_id)
    if task.author != current_user:
        audit_log('task_delete_forbidden', level='warning', user_id=current_user.id, task_id=task.id)
        abort(403)
    form = EmptyForm()
    if not form.validate_on_submit():
        abort(400)
    db.session.delete(task)
    db.session.commit()
    audit_log('task_deleted', user_id=current_user.id, task_id=task.id)
    flash('Task Deleted', 'info')
    return redirect(url_for('all_tasks'))


@app.route("/account", methods=['POST', 'GET'])
@login_required
def account():
    form = UpdateUserInfoForm()
    if form.validate_on_submit():
        if form.username.data != current_user.username:  
            old_username = current_user.username
            current_user.username = form.username.data
            db.session.commit()
            audit_log('username_updated', user_id=current_user.id, old_username=old_username, username=current_user.username)
            flash('Username Updated Successfully', 'success')
            return redirect(url_for('account'))
    elif request.method == 'GET':
        form.username.data = current_user.username 

    return render_template('account.html', title='Account Settings', form=form)


@app.route("/account/change_password", methods=['POST', 'GET'])
@login_required
def change_password():
    form = UpdateUserPassword()
    if form.validate_on_submit():
        if bcrypt.check_password_hash(current_user.password, form.old_password.data):
            current_user.password = bcrypt.generate_password_hash(form.new_password.data).decode('utf-8')
            db.session.commit()
            audit_log('password_changed', user_id=current_user.id, username=current_user.username)
            flash('Password Changed Successfully', 'success')
            return redirect(url_for('account'))
        else:
            audit_log('password_change_failure', level='warning', user_id=current_user.id, username=current_user.username)
            flash('Please Enter Correct Password', 'danger') 

    return render_template('change_password.html', title='Change Password', form=form)
