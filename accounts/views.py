from django.shortcuts import render,redirect
from django.contrib.auth import login
from .forms import RegisterForm
def register(request):
    form=RegisterForm(request.POST or None)
    if request.method=="POST" and form.is_valid(): login(request,form.save()); return redirect("dashboard")
    return render(request,"register.html",{"form":form})
