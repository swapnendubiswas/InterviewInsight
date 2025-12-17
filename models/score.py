from models import db

class Score(db.Model):
    __tablename__ = "scores"

    id = db.Column(db.Integer, primary_key=True)
    communication = db.Column(db.Integer)
    technical = db.Column(db.Integer)
    confidence = db.Column(db.Integer)
    final_score = db.Column(db.Integer)

    interview_id = db.Column(db.Integer, db.ForeignKey("interviews.id"))
