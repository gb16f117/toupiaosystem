from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from app.models import Survey, Question, Option, Response, Answer
from app import db

user_bp = Blueprint('user', __name__)

@user_bp.route('/')
def index():
    active_surveys = Survey.query.filter_by(active=True).all()
    return render_template('user/index.html', surveys=active_surveys)

@user_bp.route('/survey/<int:survey_id>')
def view_survey(survey_id):
    survey = Survey.query.get_or_404(survey_id)
    if not survey.active:
        flash('该调查已关闭', 'error')
        return redirect(url_for('user.index'))
    
    questions = Question.query.filter_by(survey_id=survey_id).order_by(Question.order).all()
    return render_template('user/survey.html', survey=survey, questions=questions)

@user_bp.route('/survey/<int:survey_id>/submit', methods=['POST'])
def submit_survey(survey_id):
    survey = Survey.query.get_or_404(survey_id)
    if not survey.active:
        return jsonify({'status': 'error', 'message': '该调查已关闭'}), 400
    
    # 创建新的响应记录
    response = Response(survey_id=survey_id)
    db.session.add(response)
    db.session.flush()  # 获取response.id
    
    # 获取所有问题
    questions = Question.query.filter_by(survey_id=survey_id).all()
    question_dict = {q.id: q for q in questions}
    
    # 处理每个问题的答案
    for question_id, question in question_dict.items():
        question_id_str = str(question_id)
        
        # 检查必填问题
        if question.required and question_id_str not in request.form:
            db.session.rollback()
            return jsonify({'status': 'error', 'message': f'问题 "{question.text}" 为必填项'}), 400
        
        if question.question_type == 'text':
            # 文本类型问题
            text_answer = request.form.get(question_id_str, '')
            if question.required and not text_answer:
                db.session.rollback()
                return jsonify({'status': 'error', 'message': f'问题 "{question.text}" 为必填项'}), 400
            
            answer = Answer(
                question_id=question_id,
                response_id=response.id,
                text_answer=text_answer
            )
            db.session.add(answer)
            
        elif question.question_type == 'single':
            # 单选题
            option_id = request.form.get(question_id_str)
            if option_id:
                answer = Answer(
                    question_id=question_id,
                    response_id=response.id,
                    selected_option_id=option_id
                )
                db.session.add(answer)
                
        elif question.question_type == 'multiple':
            # 多选题
            option_ids = request.form.getlist(f'{question_id_str}[]')
            for option_id in option_ids:
                answer = Answer(
                    question_id=question_id,
                    response_id=response.id,
                    selected_option_id=option_id
                )
                db.session.add(answer)
    
    try:
        db.session.commit()
        return jsonify({'status': 'success', 'message': '提交成功，感谢您的参与！'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'status': 'error', 'message': f'提交失败: {str(e)}'}), 500