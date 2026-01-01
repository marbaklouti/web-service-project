from flask.views import MethodView
from flask_smorest import Blueprint, abort
from flask_jwt_extended import jwt_required, get_jwt

from db import db
from models.course_item import CourseItemModel
from models.specialization import SpecializationModel
from schemas import CourseItemSchema, CourseItemUpdateSchema

blp = Blueprint("course_items", __name__, description="Operations on course items")

def _require_role(*roles):
    claims = get_jwt()
    if claims.get("role") not in roles:
        abort(403, message="Access denied.")


@blp.route("/course_item/<int:course_item_id>")
class CourseItem(MethodView):
    @blp.response(200, CourseItemSchema)
    def get(self, course_item_id):
        return CourseItemModel.query.get_or_404(course_item_id)

    @jwt_required()
    def delete(self, course_item_id):
        _require_role("admin", "teacher")
        item = CourseItemModel.query.get_or_404(course_item_id)
        db.session.delete(item)
        db.session.commit()
        return {"message": "Course item deleted."}

    @jwt_required()
    @blp.arguments(CourseItemUpdateSchema)
    @blp.response(200, CourseItemSchema)
    def put(self, data, course_item_id):
        _require_role("admin", "teacher")
        item = CourseItemModel.query.get_or_404(course_item_id)

        if "name" in data:
            item.name = data["name"]
        if "type" in data:
            item.type = data["type"]
        if "specialization_id" in data:
            SpecializationModel.query.get_or_404(data["specialization_id"])
            item.specialization_id = data["specialization_id"]

        db.session.commit()
        return item


@blp.route("/course_item")
class CourseItemList(MethodView):
    @blp.response(200, CourseItemSchema(many=True))
    def get(self):
        return CourseItemModel.query.all()

    @jwt_required()
    @blp.arguments(CourseItemSchema)
    @blp.response(201, CourseItemSchema)
    def post(self, data):
        _require_role("admin", "teacher")
        SpecializationModel.query.get_or_404(data["specialization_id"])
        item = CourseItemModel(**data)
        db.session.add(item)
        db.session.commit()
        return item


