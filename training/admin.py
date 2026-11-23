"""Content editing (courses, videos, questions) lives in Django admin at /django-admin/."""
from django.contrib import admin

from .models import (Category, Choice, Course, Module, PracticalTask, Program, ProgramCourse, Question, RubricCriterion,
                     Scenario)


class ProgramCourseInline(admin.TabularInline):
    model = ProgramCourse
    extra = 1
    autocomplete_fields = ["course"]


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ["name", "slug", "order"]
    prepopulated_fields = {"slug": ("name",)}


@admin.register(Program)
class ProgramAdmin(admin.ModelAdmin):
    list_display = ["title", "kind", "level", "order"]
    list_editable = ["order"]
    inlines = [ProgramCourseInline]
    prepopulated_fields = {"slug": ("title",)}


class ModuleInline(admin.StackedInline):
    model = Module
    extra = 0
    fields = [("order", "title"), "summary", ("video_path", "video_file"), ("poster_path", "duration_seconds"), "categories", "notes_html"]
    filter_horizontal = ["categories"]


class TaskInline(admin.StackedInline):
    model = PracticalTask
    extra = 0


class ScenarioInline(admin.StackedInline):
    model = Scenario
    extra = 0


class CriterionInline(admin.TabularInline):
    model = RubricCriterion
    extra = 0


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ["title", "section", "is_published", "pass_percent", "certificate_enabled"]
    list_filter = ["is_published", "programs"]
    search_fields = ["title"]
    prepopulated_fields = {"slug": ("title",)}
    inlines = [ModuleInline, TaskInline, ScenarioInline, CriterionInline]
    fieldsets = [
        (None, {"fields": ["title", "slug", "section", "summary", "topics", "is_published"]}),
        ("Quiz & certificate", {"fields": ["pass_percent", "certificate_enabled", "renewal_months", "require_full_watch"]}),
        ("Mock calls & shadowing", {"fields": ["mock_pass_percent", "min_shadow_days", "min_reverse_shadow_days"]}),
    ]


class ChoiceInline(admin.TabularInline):
    model = Choice
    extra = 0


@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ["text", "course", "order", "topic"]
    list_filter = ["course"]
    search_fields = ["text"]
    inlines = [ChoiceInline]
