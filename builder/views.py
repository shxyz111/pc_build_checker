from django.contrib.auth import login
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .checks import build_report
from .forms import BuildItemForm, PCBuildForm
from .models import Component, ComponentCategory, PCBuild


def home(request):
    categories = ComponentCategory.objects.all()
    return render(request, "builder/home.html", {"categories": categories})


def component_list(request):
    components = Component.objects.filter(is_active=True).select_related("category")
    category_code = request.GET.get("category")
    if category_code:
        components = components.filter(category__code=category_code)
    categories = ComponentCategory.objects.all()
    return render(request, "builder/component_list.html", {
        "components": components, "categories": categories,
        "selected_category": category_code,
    })


@login_required
def my_builds(request):
    builds = PCBuild.objects.filter(user=request.user)
    return render(request, "builder/my_builds.html", {"builds": builds})


@login_required
def build_create(request):
    if request.method == "POST":
        form = PCBuildForm(request.POST)
        if form.is_valid():
            build = form.save(commit=False)
            build.user = request.user
            build.save()
            return redirect("build_detail", pk=build.pk)
    else:
        form = PCBuildForm()
    return render(request, "builder/form.html", {"form": form, "title": "Новая сборка"})


@login_required
def build_detail(request, pk):
    build = get_object_or_404(PCBuild, pk=pk, user=request.user)
    item_form = BuildItemForm()
    report = build_report(build)
    return render(request, "builder/build_detail.html", {
        "build": build, "item_form": item_form, "report": report,
    })


@login_required
@require_POST
def build_add_item(request, pk):
    build = get_object_or_404(PCBuild, pk=pk, user=request.user)
    form = BuildItemForm(request.POST)
    if form.is_valid():
        item = form.save(commit=False)
        item.build = build
        item.save()
    return redirect("build_detail", pk=build.pk)


@login_required
@require_POST
def build_remove_item(request, pk, item_pk):
    build = get_object_or_404(PCBuild, pk=pk, user=request.user)
    item = get_object_or_404(build.items, pk=item_pk)
    item.delete()
    return redirect("build_detail", pk=build.pk)


def signup(request):
    if request.method == "POST":
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect("my_builds")
    else:
        form = UserCreationForm()
    return render(request, "registration/signup.html", {"form": form})
