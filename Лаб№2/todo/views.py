from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from .forms import TodoForm, TodoFilterForm
from .models import Todo

# Create your views here.

# Модификация в рамках лабораторной работы

def homeView(request):
    if request.method == "POST":
        task_text = request.POST.get('task', '').strip()

        # Проверка на пустую задачу
        if not task_text:
            messages.error(request, "Задача не может быть пустой или состоять только из пробелов.")
            return redirect('home')

        # Проверка на длину задачи (до 200 символов)
        if len(task_text) > 200:
            messages.error(request, "Задача не может быть длиннее 200 символов.")
            return redirect('home')

        # Если все проверки пройдены — создаём задачу
        Todo.objects.create(task=task_text)
        messages.success(request, "Задача успешно добавлена!")
        return redirect('home')


def completeTaskView(request, id):
    task = get_object_or_404(Todo, id=id)
    if task.completed:
        task.completed = False
        messages.error(request, 'Marked Task As Uncompleted.')
    else:
        task.completed = True
        messages.success(request, 'Marked Task As Completed.')
    task.save()
    return redirect(homeView)

def editTaskView(request, id):
    task = get_object_or_404(Todo, id=id)
    if request.method == "POST":
        form = TodoForm(request.POST, instance=task)
        if form.is_valid():
            form.save()
            messages.info(request, 'Task Edited')
            return redirect(homeView)
    else:
        form = TodoForm(instance=task)
    todoList = Todo.objects.all().order_by('completed').exclude(id=id)
    return render (request, 'todo/index.html', context={
        'todoList':todoList,
        'form':form
    })

def deleteTaskView(request, id):
    task = get_object_or_404(Todo, id=id)
    task.delete()
    messages.error(request, 'Task Deleted.')
    return redirect(homeView)

def deleteAllTaskView(request):
    BATCH_SIZE = 100
    for task in Todo.objects.iterator(chunk_size=BATCH_SIZE):
        task.delete()
    messages.error(request, 'All Task Deleted.')
    return redirect(homeView)
