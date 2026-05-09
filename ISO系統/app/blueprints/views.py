from flask import Blueprint, render_template

views_bp = Blueprint('views', __name__)

@views_bp.route('/')
def index():
    return render_template('dashboard.html')

@views_bp.route('/docs')
def docs():
    return render_template('documents.html')

@views_bp.route('/iso')
def iso():
    return render_template('iso_mapping.html')

@views_bp.route('/tasks')
def tasks():
    return render_template('tasks.html')

@views_bp.route('/login')
def login():
    return render_template('login.html')

@views_bp.route('/conversions')
def conversions():
    return render_template('conversions.html', title='文件改版轉換總表')
