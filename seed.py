from app import create_app
from models import db, Movie

app = create_app()

with app.app_context():
    db.create_all()
    if Movie.query.first():
        print("Movies already seeded — skipping.")
    else:
        movies = [
            Movie(title="The Shawshank Redemption", description="Two imprisoned men bond...", release_year=1994),
            Movie(title="Inception", description="A thief who steals corporate secrets through dream-sharing technology...", release_year=2010),
            Movie(title="Parasite", description="Greed and class discrimination threaten the newly formed symbiotic relationship...", release_year=2019),
        ]
        db.session.add_all(movies)
        db.session.commit()
        print("Seeded sample movies.")
