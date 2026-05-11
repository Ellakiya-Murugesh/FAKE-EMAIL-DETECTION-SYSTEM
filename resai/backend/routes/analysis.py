from flask import Blueprint, request, jsonify, send_file
from flask_jwt_extended import jwt_required, get_jwt_identity, verify_jwt_in_request
from backend.models.db_models import db, AnalysisHistory, Report
from backend.services.analyzer import analyze_text
from backend.services.report_generator import generate_pdf_report

analysis_bp = Blueprint('analysis', __name__)


@analysis_bp.route('/analyze', methods=['POST'])
def analyze():
    data = request.get_json()
    text = data.get('text', '').strip()
    if not text:
        return jsonify({'error': 'No text provided'}), 400

    result = analyze_text(text)

    user_id = None
    try:
        verify_jwt_in_request(optional=True)
        uid = get_jwt_identity()
        user_id = int(uid) if uid else None
    except Exception:
        pass

    record = AnalysisHistory(
        user_id=user_id,
        input_text=text,
        bias_type=result['bias']['primary_bias'],
        bias_score=result['bias']['bias_score'],
        toxicity_score=result['toxicity']['overall'],
        ethical_risk=result['ethical_risk']['level'],
        rewritten_text=result['rewritten_text'],
        explanation=result['ethical_risk']['explanation']
    )
    db.session.add(record)
    db.session.commit()
    result['analysis_id'] = record.id
    return jsonify(result), 200


@analysis_bp.route('/history', methods=['GET'])
@jwt_required()
def history():
    user_id = int(get_jwt_identity())
    records = AnalysisHistory.query.filter_by(user_id=user_id).order_by(AnalysisHistory.timestamp.desc()).limit(50).all()
    return jsonify([{
        'id': r.id, 'input_text': r.input_text[:100], 'bias_type': r.bias_type,
        'bias_score': r.bias_score, 'toxicity_score': r.toxicity_score,
        'ethical_risk': r.ethical_risk, 'timestamp': r.timestamp.isoformat()
    } for r in records])


@analysis_bp.route('/stats', methods=['GET'])
@jwt_required()
def stats():
    user_id = int(get_jwt_identity())
    records = AnalysisHistory.query.filter_by(user_id=user_id).all()
    if not records:
        return jsonify({'total': 0, 'avg_bias': 0, 'avg_toxicity': 0, 'risk_counts': {}})

    risk_counts = {'Low': 0, 'Medium': 0, 'High': 0}
    bias_types = {}
    for r in records:
        risk_counts[r.ethical_risk] = risk_counts.get(r.ethical_risk, 0) + 1
        bias_types[r.bias_type] = bias_types.get(r.bias_type, 0) + 1

    return jsonify({
        'total': len(records),
        'avg_bias': round(sum(r.bias_score for r in records) / len(records), 2),
        'avg_toxicity': round(sum(r.toxicity_score for r in records) / len(records), 2),
        'risk_counts': risk_counts,
        'bias_types': bias_types
    })


@analysis_bp.route('/report/<int:analysis_id>/pdf', methods=['GET'])
def export_pdf(analysis_id):
    record = AnalysisHistory.query.get_or_404(analysis_id)
    data = {
        'input_text': record.input_text,
        'bias': {'primary_bias': record.bias_type, 'bias_score': record.bias_score},
        'toxicity': {'overall': record.toxicity_score},
        'ethical_risk': {'level': record.ethical_risk, 'explanation': record.explanation},
        'rewritten_text': record.rewritten_text
    }
    pdf = generate_pdf_report(data)
    return send_file(pdf, mimetype='application/pdf',
                     download_name=f'analysis_{analysis_id}.pdf', as_attachment=True)


@analysis_bp.route('/flag', methods=['POST'])
def flag_content():
    data = request.get_json()
    report = Report(flagged_content=data.get('content', ''), analysis_id=data.get('analysis_id'))
    db.session.add(report)
    db.session.commit()
    return jsonify({'message': 'Content flagged successfully'}), 201
