from flask import jsonify
from . import audit_bp

@audit_bp.route('/plans', methods=['GET'])
def get_audit_plans():
    return jsonify({"msg": "Audit plans"}), 200
