from flask import Blueprint
doc_bp = Blueprint('document', __name__)
from . import routes
