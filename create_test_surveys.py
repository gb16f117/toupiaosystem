from app import create_app, db
from app.models import Survey, Question, Option

def create_test_surveys():
    app = create_app()
    
    with app.app_context():
        # 清除现有测试数据（可选）
        # Survey.query.filter(Survey.title.like('测试调查%')).delete()
        # db.session.commit()
        
        # 创建5个测试调查
        surveys = [
            {
                "title": "测试调查1：客户满意度",
                "description": "了解我们的服务质量和客户满意度",
                "questions": [
                    {
                        "text": "您对我们的服务总体满意度如何？",
                        "type": "single",
                        "required": True,
                        "options": ["非常满意", "满意", "一般", "不满意", "非常不满意"]
                    },
                    {
                        "text": "您认为我们需要改进的方面有哪些？",
                        "type": "multiple",
                        "required": False,
                        "options": ["服务态度", "响应速度", "产品质量", "价格", "售后服务", "其他"]
                    },
                    {
                        "text": "您有什么其他建议或反馈？",
                        "type": "text",
                        "required": False,
                        "options": []
                    }
                ]
            },
            {
                "title": "测试调查2：产品使用体验",
                "description": "帮助我们改进产品体验",
                "questions": [
                    {
                        "text": "您使用我们的产品多长时间了？",
                        "type": "single",
                        "required": True,
                        "options": ["不到1个月", "1-6个月", "6-12个月", "1-2年", "2年以上"]
                    },
                    {
                        "text": "您最常使用的功能是什么？",
                        "type": "multiple",
                        "required": True,
                        "options": ["功能A", "功能B", "功能C", "功能D", "功能E"]
                    },
                    {
                        "text": "您对产品界面的评价是？",
                        "type": "single",
                        "required": False,
                        "options": ["非常直观", "比较容易使用", "一般", "有些复杂", "非常复杂"]
                    },
                    {
                        "text": "您希望我们添加哪些新功能？",
                        "type": "text",
                        "required": False,
                        "options": []
                    }
                ]
            },
            {
                "title": "测试调查3：员工工作环境",
                "description": "了解员工对工作环境的满意度",
                "questions": [
                    {
                        "text": "您对当前工作环境的满意度如何？",
                        "type": "single",
                        "required": True,
                        "options": ["非常满意", "满意", "一般", "不满意", "非常不满意"]
                    },
                    {
                        "text": "您认为公司需要改善的方面有哪些？",
                        "type": "multiple",
                        "required": False,
                        "options": ["办公设施", "团队协作", "管理制度", "薪资福利", "培训发展", "工作与生活平衡"]
                    },
                    {
                        "text": "您对提高工作效率有什么建议？",
                        "type": "text",
                        "required": False,
                        "options": []
                    }
                ]
            },
            {
                "title": "测试调查4：活动反馈",
                "description": "收集参与者对活动的反馈意见",
                "questions": [
                    {
                        "text": "您对本次活动的总体评价是？",
                        "type": "single",
                        "required": True,
                        "options": ["非常好", "好", "一般", "差", "非常差"]
                    },
                    {
                        "text": "您最喜欢活动的哪些环节？",
                        "type": "multiple",
                        "required": False,
                        "options": ["开场演讲", "小组讨论", "实践环节", "嘉宾分享", "互动问答", "茶歇交流"]
                    },
                    {
                        "text": "您认为活动的时长如何？",
                        "type": "single",
                        "required": True,
                        "options": ["太长", "刚好", "太短"]
                    },
                    {
                        "text": "您对下次活动有什么期望或建议？",
                        "type": "text",
                        "required": False,
                        "options": []
                    }
                ]
            },
            {
                "title": "测试调查5：网站用户体验",
                "description": "帮助我们改进网站用户体验",
                "questions": [
                    {
                        "text": "您访问我们网站的频率是？",
                        "type": "single",
                        "required": True,
                        "options": ["每天", "每周几次", "每月几次", "很少", "这是第一次"]
                    },
                    {
                        "text": "您通常通过什么设备访问我们的网站？",
                        "type": "multiple",
                        "required": True,
                        "options": ["台式电脑", "笔记本电脑", "平板电脑", "智能手机", "其他"]
                    },
                    {
                        "text": "您在使用我们的网站时遇到过哪些问题？",
                        "type": "multiple",
                        "required": False,
                        "options": ["加载速度慢", "导航不清晰", "内容难以找到", "移动端体验差", "没有遇到问题"]
                    },
                    {
                        "text": "您对网站有什么改进建议？",
                        "type": "text",
                        "required": False,
                        "options": []
                    }
                ]
            }
        ]
        
        # 添加调查和问题
        for survey_data in surveys:
            survey = Survey(
                title=survey_data["title"],
                description=survey_data["description"],
                active=True
            )
            db.session.add(survey)
            db.session.flush()  # 获取survey.id
            
            # 添加问题和选项
            for i, question_data in enumerate(survey_data["questions"]):
                question = Question(
                    survey_id=survey.id,
                    text=question_data["text"],
                    question_type=question_data["type"],
                    required=question_data["required"],
                    order=i+1
                )
                db.session.add(question)
                db.session.flush()  # 获取question.id
                
                # 添加选项（如果有）
                for j, option_text in enumerate(question_data["options"]):
                    option = Option(
                        question_id=question.id,
                        text=option_text,
                        order=j+1
                    )
                    db.session.add(option)
            
        # 提交所有更改
        db.session.commit()
        print("成功创建5个测试调查！")

if __name__ == "__main__":
    create_test_surveys()