from django import forms
from .models import BuildItem, PCBuild


class PCBuildForm(forms.ModelForm):
    class Meta:
        model = PCBuild
        fields = ["name", "budget"]


class BuildItemForm(forms.ModelForm):
    class Meta:
        model = BuildItem
        fields = ["component", "quantity"]
