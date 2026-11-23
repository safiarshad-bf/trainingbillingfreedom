from django.urls import path

from . import manage_views as m
from . import protect
from . import review as r
from . import views as v

urlpatterns = [
    path("login/", v.login_view, name="login"),
    path("logout/", v.logout_view, name="logout"),
    path("password/", v.password_change_view, name="password_change"),
    path("profile/", v.profile_view, name="profile"),
    path("agreement/", v.agreement_view, name="agreement"),
    path("stream/<int:module_id>/<str:kind>/", protect.stream, name="stream"),
    path("", v.home, name="home"),
    path("library/", v.library, name="library"),
    path("course/<slug:slug>/", v.course_view, name="course"),
    path("course/<slug:slug>/video/<int:order>/", v.module_view, name="module"),
    path("course/<slug:slug>/quiz/start/", v.quiz_start, name="quiz_start"),
    path("course/<slug:slug>/task/<int:task_id>/", v.task_done, name="task_done"),
    path("course/<slug:slug>/shadowing/add/", v.shadow_add, name="shadow_add"),
    path("course/<slug:slug>/shadowing/<int:log_id>/delete/", v.shadow_delete, name="shadow_delete"),
    path("attempt/<int:attempt_id>/", v.quiz_view, name="quiz"),
    path("attempt/<int:attempt_id>/result/", v.attempt_result, name="attempt_result"),
    path("api/progress/", v.api_progress, name="api_progress"),
    path("api/attempt/<int:attempt_id>/", v.api_attempt_state, name="api_attempt_state"),
    path("api/attempt/<int:attempt_id>/answer/", v.api_answer, name="api_answer"),
    path("api/attempt/<int:attempt_id>/finish/", v.api_finish, name="api_finish"),
    path("certificate/<str:code>.<str:fmt>", v.certificate_file, name="certificate"),
    # evaluators
    path("review/", r.review_index, name="review"),
    path("review/<int:user_id>/", r.review_trainee, name="review_trainee"),
    path("review/<int:user_id>/task/<int:tc_id>/", r.review_task, name="review_task"),
    path("review/<int:user_id>/shadow/<int:log_id>/", r.review_shadow, name="review_shadow"),
    path("review/<int:user_id>/mock/<int:scenario_id>/", r.grade_mock, name="grade_mock"),
    # admin
    path("manage/", m.dashboard, name="manage_dashboard"),
    path("manage/employees/new/", m.employee_new, name="manage_employee_new"),
    path("manage/employees/created/", m.employee_created, name="manage_employee_created"),
    path("manage/employees/<int:user_id>/", m.employee_detail, name="manage_employee"),
    path("manage/employees/<int:user_id>/action/", m.employee_action, name="manage_employee_action"),
    path("manage/assign/", m.assign_bulk, name="manage_assign"),
    path("manage/courses/", m.courses, name="manage_courses"),
    path("manage/results.csv", m.export_csv, name="manage_export"),
]
