from marshmallow import Schema, fields, validate

# -------------------
# Specializations
# -------------------
class PlainSpecializationSchema(Schema):
    id = fields.Int(dump_only=True)
    name = fields.Str(required=True)

class SpecializationSchema(PlainSpecializationSchema):
    course_items = fields.List(fields.Nested(lambda: PlainCourseItemSchema()), dump_only=True)


# -------------------
# Course Items
# -------------------
class PlainCourseItemSchema(Schema):
    id = fields.Int(dump_only=True)
    name = fields.Str(required=True)
    type = fields.Str(required=True)

class CourseItemSchema(PlainCourseItemSchema):
    specialization_id = fields.Int(required=True, load_only=True)  # input for POST/PUT
    specialization = fields.Nested(PlainSpecializationSchema(), dump_only=True)  # output only

class CourseItemUpdateSchema(Schema):
    name = fields.Str()
    type = fields.Str()
    specialization_id = fields.Int(load_only=True)


# -------------------
# Users / Auth
# -------------------
class UserSchema(Schema):
    id = fields.Int(dump_only=True)
    username = fields.Str(required=True)
    email = fields.Email(required=True)
    role = fields.Str(required=True)
    is_admin = fields.Bool(dump_only=True)

class UserRegisterSchema(Schema):
    username = fields.Str(required=True)
    email = fields.Email(required=True)
    password = fields.Str(required=True, load_only=True)
    role = fields.Str(
        required=False,
        load_only=True,
        validate=validate.OneOf(["admin", "teacher", "student", "user"])
    )

class UserLoginSchema(Schema):
    username = fields.Str(required=True)
    password = fields.Str(required=True, load_only=True)

class PasswordResetRequestSchema(Schema):
    username = fields.Str(required=True)

class PasswordResetSchema(Schema):
    new_password = fields.Str(required=True, load_only=True)





