from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from app.models import Survey, Question, Option, Response, Answer
from app import db

admin_bp = Blueprint('admin', __name__)

# 获取响应详情的API
@admin_bp.route('/response/<int:response_id>/details', methods=['GET'])
def get_response_details(response_id):
    response = Response.query.get_or_404(response_id)
    
    # 获取调查和问题
    survey = Survey.query.get(response.survey_id)
    questions = Question.query.filter_by(survey_id=survey.id).order_by(Question.order).all()
    
    # 获取该响应的所有答案
    answers = Answer.query.filter_by(response_id=response.id).all()
    answer_dict = {}
    
    for answer in answers:
        if answer.question_id not in answer_dict:
            answer_dict[answer.question_id] = []
        
        if answer.text_answer:
            answer_dict[answer.question_id].append({
                'type': 'text',
                'value': answer.text_answer
            })
        elif answer.selected_option_id:
            option = Option.query.get(answer.selected_option_id)
            if option:
                answer_dict[answer.question_id].append({
                    'type': 'option',
                    'value': option.text,
                    'option_id': option.id
                })
    
    # 构建响应数据
    result = {
        'id': response.id,
        'created_at': response.created_at.strftime('%Y-%m-%d %H:%M:%S'),
        'survey': {
            'id': survey.id,
            'title': survey.title
        },
        'questions': []
    }
    
    for question in questions:
        q_data = {
            'id': question.id,
            'text': question.text,
            'type': question.question_type,
            'answers': answer_dict.get(question.id, [])
        }
        result['questions'].append(q_data)
    
    return jsonify(result)

# 管理员登录（简化版，实际应用中应添加用户认证）
@admin_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        # 简单验证，实际应用中应使用更安全的方式
        if username == 'admin' and password == 'password':
            return redirect(url_for('admin.dashboard'))
        else:
            flash('用户名或密码错误', 'error')
    
    return render_template('admin/login.html')

# 管理员仪表板
@admin_bp.route('/')
def dashboard():
    surveys = Survey.query.order_by(Survey.created_at.desc()).all()
    return render_template('admin/dashboard.html', surveys=surveys)

# 创建新调查
@admin_bp.route('/survey/new', methods=['GET', 'POST'])
def new_survey():
    if request.method == 'POST':
        title = request.form.get('title')
        description = request.form.get('description')
        
        if not title:
            flash('标题不能为空', 'error')
            return redirect(url_for('admin.new_survey'))
        
        survey = Survey(title=title, description=description)
        db.session.add(survey)
        db.session.commit()
        
        flash('调查创建成功', 'success')
        return redirect(url_for('admin.edit_survey', survey_id=survey.id))
    
    return render_template('admin/new_survey.html')

# 编辑调查
@admin_bp.route('/survey/<int:survey_id>/edit', methods=['GET'])
def edit_survey(survey_id):
    survey = Survey.query.get_or_404(survey_id)
    questions = Question.query.filter_by(survey_id=survey_id).order_by(Question.order).all()
    return render_template('admin/edit_survey.html', survey=survey, questions=questions)

# 更新调查基本信息
@admin_bp.route('/survey/<int:survey_id>/update', methods=['POST'])
def update_survey(survey_id):
    survey = Survey.query.get_or_404(survey_id)
    
    survey.title = request.form.get('title', survey.title)
    survey.description = request.form.get('description', survey.description)
    survey.active = 'active' in request.form
    
    db.session.commit()
    flash('调查信息已更新', 'success')
    return redirect(url_for('admin.edit_survey', survey_id=survey_id))

# 添加问题
@admin_bp.route('/survey/<int:survey_id>/question/add', methods=['POST'])
def add_question(survey_id):
    survey = Survey.query.get_or_404(survey_id)
    
    text = request.form.get('text')
    question_type = request.form.get('type')
    required = 'required' in request.form
    
    if not text or not question_type:
        flash('问题文本和类型不能为空', 'error')
        return redirect(url_for('admin.edit_survey', survey_id=survey_id))
    
    # 获取当前最大的order值
    max_order = db.session.query(db.func.max(Question.order)).filter_by(survey_id=survey_id).scalar() or 0
    
    question = Question(
        survey_id=survey_id,
        text=text,
        question_type=question_type,
        required=required,
        order=max_order + 1
    )
    
    db.session.add(question)
    db.session.commit()
    
    # 如果是选择题，添加选项
    if question_type in ['single', 'multiple']:
        options = request.form.getlist('options[]')
        for i, option_text in enumerate(options):
            if option_text.strip():
                option = Option(
                    question_id=question.id,
                    text=option_text,
                    order=i
                )
                db.session.add(option)
        
        db.session.commit()
    
    flash('问题添加成功', 'success')
    return redirect(url_for('admin.edit_survey', survey_id=survey_id))

# 编辑问题
@admin_bp.route('/question/<int:question_id>/edit', methods=['GET', 'POST'])
def edit_question(question_id):
    question = Question.query.get_or_404(question_id)
    
    if request.method == 'POST':
        question.text = request.form.get('text', question.text)
        question.required = 'required' in request.form
        
        db.session.commit()
        
        # 更新选项（如果是选择题）
        if question.question_type in ['single', 'multiple']:
            # 删除现有选项
            Option.query.filter_by(question_id=question.id).delete()
            
            # 添加新选项
            options = request.form.getlist('options[]')
            for i, option_text in enumerate(options):
                if option_text.strip():
                    option = Option(
                        question_id=question.id,
                        text=option_text,
                        order=i
                    )
                    db.session.add(option)
            
            db.session.commit()
        
        flash('问题已更新', 'success')
        return redirect(url_for('admin.edit_survey', survey_id=question.survey_id))
    
    return render_template('admin/edit_question.html', question=question)

# 删除问题
@admin_bp.route('/question/<int:question_id>/delete', methods=['POST'])
def delete_question(question_id):
    question = Question.query.get_or_404(question_id)
    survey_id = question.survey_id
    
    db.session.delete(question)
    db.session.commit()
    
    flash('问题已删除', 'success')
    return redirect(url_for('admin.edit_survey', survey_id=survey_id))

# 查看调查结果
@admin_bp.route('/survey/<int:survey_id>/results')
def view_results(survey_id):
    survey = Survey.query.get_or_404(survey_id)
    questions = Question.query.filter_by(survey_id=survey_id).order_by(Question.order).all()
    responses = Response.query.filter_by(survey_id=survey_id).order_by(Response.created_at.desc()).all()
    
    # 统计结果
    results = {}
    for question in questions:
        if question.question_type == 'text':
            # 文本题统计所有回答
            text_answers = Answer.query.filter_by(question_id=question.id).all()
            results[question.id] = {
                'type': 'text',
                'answers': [answer.text_answer for answer in text_answers if answer.text_answer]
            }
        elif question.question_type in ['single', 'multiple']:
            # 选择题统计每个选项的选择次数
            options = Option.query.filter_by(question_id=question.id).all()
            option_counts = {}
            for option in options:
                count = Answer.query.filter_by(question_id=question.id, selected_option_id=option.id).count()
                option_counts[option.id] = {
                    'text': option.text,
                    'count': count
                }
            results[question.id] = {
                'type': question.question_type,
                'options': option_counts
            }
    
    return render_template('admin/results.html', survey=survey, questions=questions, responses=responses, results=results)

# 导出调查结果（CSV格式）
@admin_bp.route('/survey/<int:survey_id>/export')
def export_results(survey_id):
    import csv
    from io import StringIO
    from flask import Response
    
    survey = Survey.query.get_or_404(survey_id)
    questions = Question.query.filter_by(survey_id=survey_id).order_by(Question.order).all()
    responses = Response.query.filter_by(survey_id=survey_id).order_by(Response.created_at).all()
    
    # 创建CSV文件
    output = StringIO()
    writer = csv.writer(output)
    
    # 写入标题行
    header = ['响应ID', '提交时间']
    for question in questions:
        header.append(question.text)
    writer.writerow(header)
    
    # 写入每个响应的数据
    for response in responses:
        row = [response.id, response.created_at.strftime('%Y-%m-%d %H:%M:%S')]
        
        # 获取该响应的所有答案
        answers = Answer.query.filter_by(response_id=response.id).all()
        answer_dict = {}
        for answer in answers:
            if answer.question_id not in answer_dict:
                answer_dict[answer.question_id] = []
            
            if answer.text_answer:
                answer_dict[answer.question_id].append(answer.text_answer)
            elif answer.selected_option_id:
                option = Option.query.get(answer.selected_option_id)
                if option:
                    answer_dict[answer.question_id].append(option.text)
        
        # 填充每个问题的答案
        for question in questions:
            if question.id in answer_dict:
                if question.question_type == 'multiple':
                    row.append(', '.join(answer_dict[question.id]))
                else:
                    row.append(answer_dict[question.id][0] if answer_dict[question.id] else '')
            else:
                row.append('')
        
        writer.writerow(row)
    
    # 返回CSV文件
    return Response(
        output.getvalue(),
        mimetype='text/csv',
        headers={'Content-Disposition': f'attachment;filename=survey_{survey_id}_results.csv'}
    )