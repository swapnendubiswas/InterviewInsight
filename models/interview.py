from models import db   # 👈 THIS LINE WAS MISSING

class Interview(db.Model):
    __tablename__ = "interviews"

    id = db.Column(db.Integer, primary_key=True)
    date = db.Column(db.String(20))
    remarks = db.Column(db.Text)

    user_id = db.Column(db.Integer, db.ForeignKey("users.id"))

    scores = db.relationship(
    "Score",
    backref="interview",
    lazy=True,
    order_by="Score.id"
)

