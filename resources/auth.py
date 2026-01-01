from datetime import timedelta
from flask.views import MethodView
from flask_smorest import Blueprint, abort
from flask_jwt_extended import (
    create_access_token,
    create_refresh_token,
    jwt_required,
    get_jwt_identity,
    get_jwt,
)

from db import db
from models.user import UserModel
from models.token_blocklist import TokenBlocklistModel
from schemas import (
    UserSchema,
    UserLoginSchema,
    UserRegisterSchema,
    PasswordResetRequestSchema,
    PasswordResetSchema,
)

blp = Blueprint("auth", __name__, description="User authentication")


def _require_role(*roles):
    claims = get_jwt()
    role = claims.get("role")
    if role not in roles:
        abort(403, message=f"Required role(s): {roles}, but you have: {role}")


@blp.route("/register")
class UserRegister(MethodView):
    @blp.arguments(UserRegisterSchema)
    @blp.response(201, UserSchema)
    def post(self, user_data):
        if UserModel.query.filter_by(username=user_data["username"]).first():
            abort(400, message="Username already exists.")

        role = user_data.get("role", "user")

        user = UserModel(username=user_data["username"], role=role)
        user.set_password(user_data["password"])

        db.session.add(user)
        db.session.commit()
        return user


@blp.route("/login")
class UserLogin(MethodView):
    @blp.arguments(UserLoginSchema)
    def post(self, login_data):
        user = UserModel.query.filter_by(username=login_data["username"]).first()

        if not user or not user.check_password(login_data["password"]):
            abort(401, message="Bad username or password.")

        additional_claims = {
            "role": user.role,
            "is_admin": user.is_admin,
        }

        access_token = create_access_token(
            identity=str(user.id),
            additional_claims=additional_claims,
            expires_delta=timedelta(hours=1),
        )

        refresh_token = create_refresh_token(
            identity=str(user.id),
            additional_claims=additional_claims,
        )

        return {"access_token": access_token, "refresh_token": refresh_token}


@blp.route("/refresh")
class TokenRefresh(MethodView):
    @jwt_required(refresh=True)
    def post(self):
        user_id = int(get_jwt_identity())
        user = UserModel.query.get(user_id)
        if not user:
            abort(401, message="User not found.")

        claims = {
            "role": user.role,
            "is_admin": user.is_admin,
        }

        access_token = create_access_token(
            identity=str(user.id),
            additional_claims=claims,
            expires_delta=timedelta(hours=1),
        )

        return {"access_token": access_token}


@blp.route("/logout")
class UserLogout(MethodView):
    @jwt_required()
    def post(self):
        jti = get_jwt()["jti"]
        db.session.add(TokenBlocklistModel(jti=jti))
        db.session.commit()
        return {"message": "Successfully logged out."}


@blp.route("/password-reset/request")
class PasswordResetRequest(MethodView):
    @blp.arguments(PasswordResetRequestSchema)
    def post(self, request_data):
        user = UserModel.query.filter_by(username=request_data["username"]).first()
        if not user:
            abort(404, message="User not found.")

        reset_token = create_access_token(
            identity=str(user.id),
            additional_claims={"password_reset": True},
            expires_delta=timedelta(minutes=15),
        )
        return {"reset_token": reset_token}


@blp.route("/password-reset")
class PasswordResetConfirm(MethodView):
    @jwt_required()
    @blp.arguments(PasswordResetSchema)
    def post(self, reset_data):
        claims = get_jwt()

        if not claims.get("password_reset"):
            abort(400, message="Invalid password reset token.")

        user_id = int(get_jwt_identity())
        user = UserModel.query.get_or_404(user_id)

        user.set_password(reset_data["new_password"])
        db.session.commit()

        return {"message": "Password updated successfully."}


@blp.route("/me")
class Me(MethodView):
    @jwt_required()
    @blp.response(200, UserSchema)
    def get(self):
        user_id = int(get_jwt_identity())
        user = UserModel.query.get_or_404(user_id)
        return user


@blp.route("/users/<int:user_id>")
class UserDelete(MethodView):
    @jwt_required()
    def delete(self, user_id):
        _require_role("admin")

        user = UserModel.query.get(user_id)
        if not user:
            abort(404, message="User not found.")

        db.session.delete(user)
        db.session.commit()
        return {"message": f"User '{user.username}' deleted successfully."}


@blp.route("/users/students")
class StudentList(MethodView):
    @jwt_required()
    @blp.response(200, UserSchema(many=True))
    def get(self):
        _require_role("admin")
        return UserModel.query.filter_by(role="student").order_by(UserModel.id).all()
