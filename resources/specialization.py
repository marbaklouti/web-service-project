from flask.views import MethodView
from flask_smorest import Blueprint, abort
from flask_jwt_extended import jwt_required, get_jwt

from db import db
from models.specialization import SpecializationModel
from schemas import SpecializationSchema

blp = Blueprint("specializations", __name__, description="Operations on specializations")

def _require_role(*roles):
    claims = get_jwt()
    if claims.get("role") not in roles:
        abort(403, message="Access denied.")


@blp.route("/specialization/<int:specialization_id>")
class Specialization(MethodView):
    @blp.response(200, SpecializationSchema)
    def get(self, specialization_id):
        return SpecializationModel.query.get_or_404(specialization_id)

    @jwt_required()
    def delete(self, specialization_id):
        _require_role("admin")
        spec = SpecializationModel.query.get_or_404(specialization_id)
        db.session.delete(spec)
        db.session.commit()
        return {"message": "Specialization deleted."}


@blp.route("/specialization")
class SpecializationList(MethodView):
    @blp.response(200, SpecializationSchema(many=True))
    def get(self):
        return SpecializationModel.query.all()

    @jwt_required()
    @blp.arguments(SpecializationSchema)
    @blp.response(201, SpecializationSchema)
    def post(self, data):
        _require_role("admin")

        if SpecializationModel.query.filter_by(name=data["name"]).first():
            abort(400, message="Specialization already exists.")

        spec = SpecializationModel(**data)
        db.session.add(spec)
        db.session.commit()
        return spec







