from flask import Flask, render_template, redirect, url_for, flash, request, abort
from config import Config
from models import db, User, Movie, Review
from forms import RegistrationForm, LoginForm, ReviewForm
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from datetime import datetime

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)

    login_manager = LoginManager()
    login_manager.login_view = "login"
    login_manager.init_app(app)

    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    @app.route("/")
    def index():
        return redirect(url_for("movies"))

    @app.route("/register", methods=["GET", "POST"])
    def register():
        if current_user.is_authenticated:
            return redirect(url_for("movies"))
        form = RegistrationForm()
        if form.validate_on_submit():
            if User.query.filter((User.username == form.username.data) | (User.email == form.email.data)).first():
                flash("Username or email already taken.", "warning")
                return redirect(url_for("register"))
            user = User(username=form.username.data, email=form.email.data)
            user.set_password(form.password.data)
            db.session.add(user)
            db.session.commit()
            flash("Registration successful. Please login.", "success")
            return redirect(url_for("login"))
        return render_template("register.html", form=form)

    @app.route("/login", methods=["GET", "POST"])
    def login():
        if current_user.is_authenticated:
            return redirect(url_for("movies"))
        form = LoginForm()
        if form.validate_on_submit():
            user = User.query.filter_by(email=form.email.data).first()
            if user and user.check_password(form.password.data):
                login_user(user)
                flash("Logged in successfully.", "success")
                next_page = request.args.get("next")
                return redirect(next_page or url_for("movies"))
            flash("Invalid email or password.", "danger")
        return render_template("login.html", form=form)

    @app.route("/logout")
    @login_required
    def logout():
        logout_user()
        flash("You have been logged out.", "info")
        return redirect(url_for("login"))

    @app.route("/movies")
    def movies():
        all_movies = Movie.query.order_by(Movie.title).all()
        return render_template("movies.html", movies=all_movies)

    @app.route("/movies/<int:movie_id>")
    def movie_detail(movie_id):
        movie = Movie.query.get_or_404(movie_id)
        review_form = ReviewForm()
        reviews = Review.query.filter_by(movie_id=movie.id).order_by(Review.timestamp.desc()).all()
        return render_template("movie_detail.html", movie=movie, reviews=reviews, form=review_form)

    # review submission must be protected
    @app.route("/movies/<int:movie_id>/review", methods=["POST"])
    @login_required
    def add_review(movie_id):
        movie = Movie.query.get_or_404(movie_id)
        form = ReviewForm()
        if form.validate_on_submit():
            # prevent user from adding multiple reviews for same movie (optional)
            existing = Review.query.filter_by(user_id=current_user.id, movie_id=movie.id).first()
            if existing:
                flash("You have already submitted a review for this movie.", "warning")
                return redirect(url_for("movie_detail", movie_id=movie.id))

            review = Review(
                user_id=current_user.id,
                movie_id=movie.id,
                rating=int(form.rating.data),
                comment=form.comment.data,
                timestamp=datetime.utcnow()
            )
            db.session.add(review)
            db.session.commit()
            flash("Thank you — your review has been submitted.", "success")
            return redirect(url_for("movie_detail", movie_id=movie.id))
        # validation failed
        for field, errors in form.errors.items():
            for err in errors:
                flash(f"{field}: {err}", "danger")
        return redirect(url_for("movie_detail", movie_id=movie.id))

    @app.route("/my_reviews")
    @login_required
    def my_reviews():
        # show only current user's reviews
        reviews = Review.query.filter_by(user_id=current_user.id).order_by(Review.timestamp.desc()).all()
        return render_template("my_reviews.html", reviews=reviews)

    return app

if __name__ == "__main__":
    app = create_app()
    with app.app_context():
        db.create_all()  # creates db file if missing
    app.run(debug=True)
