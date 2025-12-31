"""
Flask 部落格應用程式
現代化重構版本 - 包含安全性強化與最佳實踐
"""
import os
import hashlib
from datetime import date
from functools import wraps

from dotenv import load_dotenv
from flask import Flask, render_template, redirect, url_for, flash, abort, request
from flask_ckeditor import CKEditor
from flask_login import (
    UserMixin,
    login_user,
    LoginManager,
    login_required,
    current_user,
    logout_user,
)
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.orm import relationship, DeclarativeBase
from werkzeug.security import generate_password_hash, check_password_hash

from forms import LoginForm, RegisterForm, CreatePostForm, CommentForm

# 載入環境變數
load_dotenv()


# 資料庫基礎類別
class Base(DeclarativeBase):
    pass


db = SQLAlchemy(model_class=Base)
login_manager = LoginManager()


def create_app():
    """應用程式工廠函式"""
    app = Flask(__name__)

    # 安全性設定 - 從環境變數讀取
    app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", os.urandom(24).hex())
    app.config["SQLALCHEMY_DATABASE_URI"] = os.environ.get(
        "DATABASE_URL", "sqlite:///blog.db"
    )
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    # 初始化擴展
    db.init_app(app)
    login_manager.init_app(app)
    CKEditor(app)

    # 註冊 Gravatar 過濾器
    @app.template_filter("gravatar")
    def gravatar_url(email, size=100, default="retro", rating="g"):
        """產生 Gravatar URL"""
        email_hash = hashlib.md5(email.lower().strip().encode("utf-8")).hexdigest()
        return f"https://www.gravatar.com/avatar/{email_hash}?s={size}&d={default}&r={rating}"

    # 註冊路由
    register_routes(app)

    # 建立資料庫表格
    with app.app_context():
        db.create_all()

    return app


# ============== 資料模型 ==============


class User(UserMixin, db.Model):
    """使用者模型"""

    __tablename__ = "users"
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(100), unique=True, nullable=False)
    password = db.Column(db.String(256), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    posts = relationship("BlogPost", back_populates="author", cascade="all, delete-orphan")
    comments = relationship("Comment", back_populates="comment_author", cascade="all, delete-orphan")


class BlogPost(db.Model):
    """部落格文章模型"""

    __tablename__ = "blog_posts"
    id = db.Column(db.Integer, primary_key=True)
    author_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    author = relationship("User", back_populates="posts")
    title = db.Column(db.String(250), unique=True, nullable=False)
    subtitle = db.Column(db.String(250), nullable=False)
    date = db.Column(db.String(250), nullable=False)
    body = db.Column(db.Text, nullable=False)
    img_url = db.Column(db.String(500), nullable=False)
    comments = relationship("Comment", back_populates="parent_post", cascade="all, delete-orphan")


class Comment(db.Model):
    """評論模型"""

    __tablename__ = "comments"
    id = db.Column(db.Integer, primary_key=True)
    post_id = db.Column(db.Integer, db.ForeignKey("blog_posts.id"), nullable=False)
    author_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    parent_post = relationship("BlogPost", back_populates="comments")
    comment_author = relationship("User", back_populates="comments")
    text = db.Column(db.Text, nullable=False)


# ============== 使用者載入 ==============


@login_manager.user_loader
def load_user(user_id):
    """Flask-Login 使用者載入回調"""
    return db.session.get(User, int(user_id))


# ============== 裝飾器 ==============


def admin_only(f):
    """管理員權限裝飾器"""

    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or current_user.id != 1:
            return abort(403)
        return f(*args, **kwargs)

    return decorated_function


# ============== 路由註冊 ==============


def register_routes(app):
    """註冊所有路由"""

    @app.route("/")
    def get_all_posts():
        """首頁 - 顯示所有文章"""
        page = request.args.get("page", 1, type=int)
        per_page = 6
        pagination = db.paginate(
            db.select(BlogPost).order_by(BlogPost.id.desc()),
            page=page,
            per_page=per_page,
        )
        return render_template(
            "index.html",
            all_posts=pagination.items,
            pagination=pagination,
            current_user=current_user,
        )

    @app.route("/register", methods=["GET", "POST"])
    def register():
        """使用者註冊"""
        form = RegisterForm()
        if form.validate_on_submit():
            # 檢查 email 是否已存在
            existing_user = db.session.execute(
                db.select(User).where(User.email == form.email.data)
            ).scalar()

            if existing_user:
                flash("此電子郵件已被註冊，請直接登入！", "warning")
                return redirect(url_for("login"))

            # 建立新使用者
            new_user = User(
                email=form.email.data,
                name=form.name.data,
                password=generate_password_hash(
                    form.password.data,
                    method="pbkdf2:sha256",
                    salt_length=16,
                ),
            )
            db.session.add(new_user)
            db.session.commit()

            login_user(new_user)
            flash("註冊成功！歡迎加入！", "success")
            return redirect(url_for("get_all_posts"))

        return render_template("register.html", form=form, current_user=current_user)

    @app.route("/login", methods=["GET", "POST"])
    def login():
        """使用者登入"""
        form = LoginForm()
        if form.validate_on_submit():
            user = db.session.execute(
                db.select(User).where(User.email == form.email.data)
            ).scalar()

            if not user:
                flash("此電子郵件不存在，請先註冊！", "error")
                return redirect(url_for("login"))

            if not check_password_hash(user.password, form.password.data):
                flash("密碼不正確，請再試一次！", "error")
                return redirect(url_for("login"))

            login_user(user)
            flash("登入成功！", "success")
            return redirect(url_for("get_all_posts"))

        return render_template("login.html", form=form, current_user=current_user)

    @app.route("/logout")
    @login_required
    def logout():
        """使用者登出"""
        logout_user()
        flash("您已成功登出！", "info")
        return redirect(url_for("get_all_posts"))

    @app.route("/post/<int:post_id>", methods=["GET", "POST"])
    def show_post(post_id):
        """顯示單篇文章"""
        form = CommentForm()
        requested_post = db.session.get(BlogPost, post_id)

        if not requested_post:
            return abort(404)

        if form.validate_on_submit():
            if not current_user.is_authenticated:
                flash("您需要登入才能發表評論！", "warning")
                return redirect(url_for("login"))

            new_comment = Comment(
                text=form.comment_text.data,
                comment_author=current_user,
                parent_post=requested_post,
            )
            db.session.add(new_comment)
            db.session.commit()
            flash("評論發表成功！", "success")
            return redirect(url_for("show_post", post_id=post_id))

        return render_template(
            "post.html", post=requested_post, form=form, current_user=current_user
        )

    @app.route("/about")
    def about():
        """關於頁面"""
        return render_template("about.html", current_user=current_user)

    @app.route("/contact")
    def contact():
        """聯絡頁面"""
        return render_template("contact.html", current_user=current_user)

    @app.route("/new-post", methods=["GET", "POST"])
    @admin_only
    def add_new_post():
        """新增文章（僅限管理員）"""
        form = CreatePostForm()
        if form.validate_on_submit():
            new_post = BlogPost(
                title=form.title.data,
                subtitle=form.subtitle.data,
                body=form.body.data,
                img_url=form.img_url.data,
                author=current_user,
                date=date.today().strftime("%Y年%m月%d日"),
            )
            db.session.add(new_post)
            db.session.commit()
            flash("文章發布成功！", "success")
            return redirect(url_for("get_all_posts"))

        return render_template(
            "make-post.html", form=form, is_edit=False, current_user=current_user
        )

    @app.route("/edit-post/<int:post_id>", methods=["GET", "POST"])
    @admin_only
    def edit_post(post_id):
        """編輯文章（僅限管理員）"""
        post = db.session.get(BlogPost, post_id)
        if not post:
            return abort(404)

        edit_form = CreatePostForm(
            title=post.title,
            subtitle=post.subtitle,
            img_url=post.img_url,
            body=post.body,
        )

        if edit_form.validate_on_submit():
            post.title = edit_form.title.data
            post.subtitle = edit_form.subtitle.data
            post.img_url = edit_form.img_url.data
            post.body = edit_form.body.data
            db.session.commit()
            flash("文章更新成功！", "success")
            return redirect(url_for("show_post", post_id=post.id))

        return render_template(
            "make-post.html", form=edit_form, is_edit=True, current_user=current_user
        )

    @app.route("/delete/<int:post_id>")
    @admin_only
    def delete_post(post_id):
        """刪除文章（僅限管理員）"""
        post_to_delete = db.session.get(BlogPost, post_id)
        if post_to_delete:
            db.session.delete(post_to_delete)
            db.session.commit()
            flash("文章已刪除！", "info")
        return redirect(url_for("get_all_posts"))

    # 錯誤處理
    @app.errorhandler(404)
    def page_not_found(e):
        return render_template("error.html", error_code=404, message="找不到頁面"), 404

    @app.errorhandler(403)
    def forbidden(e):
        return render_template("error.html", error_code=403, message="沒有權限訪問"), 403

    @app.errorhandler(500)
    def internal_error(e):
        return render_template("error.html", error_code=500, message="伺服器錯誤"), 500


# 建立應用程式實例
app = create_app()

if __name__ == "__main__":
    app.run(debug=os.environ.get("FLASK_DEBUG", "false").lower() == "true")
