// 调查表单JavaScript
document.addEventListener('DOMContentLoaded', function() {
    const surveyForm = document.getElementById('survey-form');
    const successModal = document.getElementById('success-modal');
    const closeBtn = document.querySelector('.close');
    const backToHomeBtn = document.getElementById('back-to-home');
    
    if (surveyForm) {
        surveyForm.addEventListener('submit', function(e) {
            e.preventDefault();
            
            // 验证必填项
            const requiredQuestions = document.querySelectorAll('.question-container[data-required="true"]');
            let isValid = true;
            
            requiredQuestions.forEach(function(question) {
                const questionId = question.getAttribute('data-question-id');
                let answered = false;
                
                // 检查不同类型的问题
                const inputs = question.querySelectorAll('input, textarea');
                inputs.forEach(function(input) {
                    if (input.type === 'text' || input.tagName === 'TEXTAREA') {
                        if (input.value.trim()) {
                            answered = true;
                        }
                    } else if (input.type === 'radio' || input.type === 'checkbox') {
                        if (input.checked) {
                            answered = true;
                        }
                    }
                });
                
                if (!answered) {
                    isValid = false;
                    question.classList.add('error');
                    
                    // 添加错误提示
                    let errorMsg = question.querySelector('.error-message');
                    if (!errorMsg) {
                        errorMsg = document.createElement('div');
                        errorMsg.className = 'error-message';
                        errorMsg.textContent = '此问题为必填项';
                        question.querySelector('.question-body').appendChild(errorMsg);
                    }
                } else {
                    question.classList.remove('error');
                    const errorMsg = question.querySelector('.error-message');
                    if (errorMsg) {
                        errorMsg.remove();
                    }
                }
            });
            
            if (!isValid) {
                return;
            }
            
            // 收集表单数据
            const formData = new FormData(surveyForm);
            
            // 获取当前URL中的survey_id
            const pathParts = window.location.pathname.split('/');
            const surveyId = pathParts[pathParts.indexOf('survey') + 1];
            
            // 发送AJAX请求
            fetch(`/survey/${surveyId}/submit`, {
                method: 'POST',
                body: formData
            })
            .then(response => response.json())
            .then(data => {
                if (data.status === 'success') {
                    // 显示成功模态框
                    successModal.style.display = 'block';
                } else {
                    // 显示错误信息
                    alert(data.message || '提交失败，请重试');
                }
            })
            .catch(error => {
                console.error('Error:', error);
                alert('提交失败，请重试');
            });
        });
    }
    
    // 关闭模态框
    if (closeBtn) {
        closeBtn.addEventListener('click', function() {
            successModal.style.display = 'none';
        });
    }
    
    // 返回首页按钮
    if (backToHomeBtn) {
        backToHomeBtn.addEventListener('click', function() {
            window.location.href = '/';
        });
    }
    
    // 点击模态框外部关闭
    window.addEventListener('click', function(event) {
        if (event.target == successModal) {
            successModal.style.display = 'none';
        }
    });
    
    // 添加错误样式
    document.head.insertAdjacentHTML('beforeend', `
        <style>
            .error {
                border: 1px solid #e74c3c !important;
            }
            
            .error-message {
                color: #e74c3c;
                font-size: 12px;
                margin-top: 5px;
            }
            
            .question-container.error {
                border-left: 3px solid #e74c3c;
                padding-left: 10px;
            }
        </style>
    `);
});