"""
Flask 部落格表單定義
使用 Flask-WTF 和 WTForms
"""
from flask_wtf import FlaskForm
from wtforms import StringField, SubmitField, PasswordField
from wtforms.validators import DataRequired, URL, Email, Length
from flask_ckeditor import CKEditorField


class CreatePostForm(FlaskForm):
    """文章建立/編輯表單"""

    title = StringField(
        "文章標題",
        validators=[DataRequired(message="請輸入文章標題"), Length(max=250)],
    )
    subtitle = StringField(
        "副標題",
        validators=[DataRequired(message="請輸入副標題"), Length(max=250)],
    )
    img_url = StringField(
        "封面圖片網址",
        validators=[
            DataRequired(message="請輸入封面圖片網址"),
            URL(message="請輸入有效的網址"),
        ],
    )
    body = CKEditorField("文章內容", validators=[DataRequired(message="請輸入文章內容")])
    submit = SubmitField("發布文章")


class RegisterForm(FlaskForm):
    """使用者註冊表單"""

    email = StringField(
        "電子郵件",
        validators=[
            DataRequired(message="請輸入電子郵件"),
            Email(message="請輸入有效的電子郵件地址"),
        ],
    )
    password = PasswordField(
        "密碼",
        validators=[
            DataRequired(message="請輸入密碼"),
            Length(min=6, message="密碼至少需要 6 個字元"),
        ],
    )
    name = StringField(
        "姓名",
        validators=[
            DataRequired(message="請輸入姓名"),
            Length(max=100),
        ],
    )
    submit = SubmitField("立即註冊")


class LoginForm(FlaskForm):
    """使用者登入表單"""

    email = StringField(
        "電子郵件",
        validators=[
            DataRequired(message="請輸入電子郵件"),
            Email(message="請輸入有效的電子郵件地址"),
        ],
    )
    password = PasswordField(
        "密碼",
        validators=[DataRequired(message="請輸入密碼")],
    )
    submit = SubmitField("登入")


class CommentForm(FlaskForm):
    """評論表單"""

    comment_text = CKEditorField("發表評論", validators=[DataRequired(message="請輸入評論內容")])
    submit = SubmitField("發表評論")
