from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity, verify_jwt_in_request
from backend.models.db_models import db, AnalysisHistory
from backend.services.email_analyzer import analyze_email

email_bp = Blueprint('email', __name__)


@email_bp.route('/analyze-email', methods=['POST'])
def analyze_email_content():
    """Analyze email for spam, phishing, and misinformation"""
    data = request.get_json()
    
    text = data.get('text', '').strip()
    subject = data.get('subject', '').strip()
    sender = data.get('sender', '').strip()
    email_type = data.get('email_type', 'general')
    
    if not text:
        return jsonify({'error': 'No email content provided'}), 400
    
    # Analyze email
    result = analyze_email(text, subject, sender, email_type)
    
    # Get user ID if logged in
    user_id = None
    try:
        verify_jwt_in_request(optional=True)
        uid = get_jwt_identity()
        user_id = int(uid) if uid else None
    except Exception:
        pass
    
    # Save to database
    record = AnalysisHistory(
        user_id=user_id,
        input_text=f"[EMAIL] Subject: {subject}\n{text[:500]}",
        bias_type="email_analysis",
        bias_score=result.get('spam', {}).get('spam_score', 0),
        toxicity_score=result.get('phishing', {}).get('phishing_score', 0),
        ethical_risk=result.get('safety_level', 'Unknown'),
        rewritten_text=result.get('recommendation', ''),
        explanation=f"Overall Risk: {result.get('overall_risk', 0)}"
    )
    db.session.add(record)
    db.session.commit()
    
    result['analysis_id'] = record.id
    return jsonify(result), 200


@email_bp.route('/email-stats', methods=['GET'])
@jwt_required()
def email_stats():
    """Get email analysis statistics for logged-in user"""
    user_id = int(get_jwt_identity())
    
    records = AnalysisHistory.query.filter_by(
        user_id=user_id,
        bias_type="email_analysis"
    ).all()
    
    if not records:
        return jsonify({
            'total': 0,
            'spam_count': 0,
            'phishing_count': 0,
            'safe_count': 0
        })
    
    spam_count = sum(1 for r in records if r.bias_score > 0.4)
    phishing_count = sum(1 for r in records if r.toxicity_score > 0.5)
    safe_count = len(records) - spam_count - phishing_count
    
    return jsonify({
        'total': len(records),
        'spam_count': spam_count,
        'phishing_count': phishing_count,
        'safe_count': safe_count,
        'recent': [{
            'id': r.id,
            'text': r.input_text[:100],
            'risk': r.ethical_risk,
            'timestamp': r.timestamp.isoformat()
        } for r in records[-10:]]
    })
