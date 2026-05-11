from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required, get_jwt_identity
from backend.models.db_models import db, User, AnalysisHistory, Report

admin_bp = Blueprint('admin', __name__)


def require_admin():
    uid = int(get_jwt_identity())
    user = User.query.get(uid)
    return user and user.is_admin, user


@admin_bp.route('/reports', methods=['GET'])
@jwt_required()
def get_reports():
    is_admin, _ = require_admin()
    if not is_admin:
        return jsonify({'error': 'Forbidden'}), 403
    reports = Report.query.order_by(Report.created_at.desc()).all()
    return jsonify([{
        'id': r.id, 'flagged_content': r.flagged_content,
        'status': r.status, 'created_at': r.created_at.isoformat()
    } for r in reports])


@admin_bp.route('/reports/<int:report_id>', methods=['PATCH'])
@jwt_required()
def update_report(report_id):
    is_admin, _ = require_admin()
    if not is_admin:
        return jsonify({'error': 'Forbidden'}), 403
    report = Report.query.get_or_404(report_id)
    data = request.get_json()
    report.status = data.get('status', report.status)
    db.session.commit()
    return jsonify({'message': 'Updated'})


@admin_bp.route('/users', methods=['GET'])
@jwt_required()
def get_users():
    is_admin, _ = require_admin()
    if not is_admin:
        return jsonify({'error': 'Forbidden'}), 403
    users = User.query.all()
    return jsonify([{
        'id': u.id, 'username': u.username, 'email': u.email,
        'is_admin': u.is_admin, 'created_at': u.created_at.isoformat()
    } for u in users])


@admin_bp.route('/overview', methods=['GET'])
@jwt_required()
def overview():
    is_admin, _ = require_admin()
    if not is_admin:
        return jsonify({'error': 'Forbidden'}), 403
    return jsonify({
        'total_users': User.query.count(),
        'total_analyses': AnalysisHistory.query.count(),
        'pending_reports': Report.query.filter_by(status='pending').count(),
        'high_risk': AnalysisHistory.query.filter_by(ethical_risk='High').count()
    })
