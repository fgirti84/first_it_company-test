import json
from django.shortcuts import render, get_object_or_404, redirect
from django.http import JsonResponse, HttpResponseNotAllowed
from django.views.decorators.http import require_http_methods
from django.db.models import Q
from .models import Record, Status, Type, Category, Subcategory
from .forms import RecordForm


def record_list(request):
    """Главная страница список записей с фильтрацией"""
    records = Record.objects.select_related("status", "type", "category", "subcategory").all()

    date_from = request.GET.get("date_from", "")
    date_to = request.GET.get("date_to", "")
    status_id = request.GET.get("status", "")
    type_id = request.GET.get("type", "")
    category_id = request.GET.get("category", "")
    subcategory_id = request.GET.get("subcategory", "")

    if date_from:
        records = records.filter(date__gte=date_from)
    if date_to:
        records = records.filter(date__lte=date_to)
    if status_id:
        records = records.filter(status_id=status_id)
    if type_id:
        records = records.filter(type_id=type_id)
    if category_id:
        records = records.filter(category_id=category_id)
    if subcategory_id:
        records = records.filter(subcategory_id=subcategory_id)

    context = {
        "records": records,
        "statuses": Status.objects.all(),
        "types": Type.objects.all(),
        "categories": Category.objects.all(),
        "subcategories": Subcategory.objects.all(),
        "filter": {
            "date_from": date_from,
            "date_to": date_to,
            "status": status_id,
            "type": type_id,
            "category": category_id,
            "subcategory": subcategory_id,
        },
    }
    return render(request, "dds/record_list.html", context)


def record_create(request):
    """Создание новой записи"""
    if request.method == "POST":
        form = RecordForm(request.POST)

        if form.is_valid():
            form.save()
            return redirect("record_list")
    else:
        form = RecordForm(initial={"date": ""})
        
    return render(request, "dds/record_form.html", {
        "form": form,
        "title": "Новая запись",
        "statuses": Status.objects.all(),
        "types": Type.objects.all(),
        "categories": Category.objects.all(),
        "subcategories": Subcategory.objects.all(),
    })


def record_edit(request, pk):
    """Редактирование записи"""
    record = get_object_or_404(Record, pk=pk)
    if request.method == "POST":
        form = RecordForm(request.POST, instance=record)
        
        if form.is_valid():
            form.save()
            
            return redirect("record_list")
    else:
        form = RecordForm(instance=record)
        
    return render(request, "dds/record_form.html", {
        "form": form,
        "date": record.date,
        "title": "Редактирование записи",
        "record": record,
        "statuses": Status.objects.all(),
        "types": Type.objects.all(),
        "categories": Category.objects.all(),
        "subcategories": Subcategory.objects.all(),
    })


def record_delete(request, pk):
    """Удаление записи"""
    record = get_object_or_404(Record, pk=pk)
    if request.method == "POST":
        record.delete()
        return redirect("record_list")
    return render(request, "dds/record_confirm_delete.html", {"record": record})


def get_subcategories_by_category(request):
    """Возвращает подкатегории"""
    category_id = request.GET.get("category_id")
    if not category_id:
        return JsonResponse([], safe=False)
    subcategories = Subcategory.objects.filter(category_id=category_id).values("id", "name")
    return JsonResponse(list(subcategories), safe=False)


def directories(request):
    """Страница управления справочниками"""
    context = {
        "statuses": Status.objects.all(),
        "types": Type.objects.all(),
        "categories": Category.objects.all(),
        "subcategories": Subcategory.objects.select_related("category").all(),
    }
    return render(request, "dds/directories.html", context)


@require_http_methods(["POST"])
def directory_create(request, model_name):
    """Создание элемента справочника"""
    data = json.loads(request.body)
    name = data.get("name", "").strip()
    
    if not name:
        return JsonResponse({"error": "Название не может быть пустым"}, status=400)

    model_map = {
        "status": Status,
        "type": Type,
        "category": Category,
        "subcategory": Subcategory,
    }

    model = model_map.get(model_name)
    if not model:
        return JsonResponse({"error": "Неверная модель"}, status=400)

    extra = {}
    if model_name == "subcategory":
        category_id = data.get("category_id")
        
        if not category_id:
            return JsonResponse({"error": "Необходимо указать категорию"}, status=400)
        extra["category_id"] = category_id

    if model_name == "subcategory":
        if model.objects.filter(name__iexact=name.lower().strip(), category__id=data.get("category_id")).exists():
            category = Category.objects.get(id=data.get("category_id"))
            return JsonResponse({"error": f"Запись с таким именем '{name}' в категории '{category.name}' уже существует в таблице {model_name}"},
                                status=400)
    elif model.objects.filter(name__iexact=name.lower().strip()).exists():
        return JsonResponse({"error": f"Запись с таким именем '{name}' уже существует в таблице {model_name}"}, status=400)


    try:
        obj = model.objects.create(name=name, **extra)
    except Exception as err:
        return JsonResponse({"error": str(err)}, status=500)
    return JsonResponse({"id": obj.id, "name": obj.name})


@require_http_methods(["POST"])
def directory_edit(request, model_name, pk):
    data = json.loads(request.body)
    name = data.get("name", "").strip()
    
    if not name:
        return JsonResponse({"error": "Название не может быть пустым"}, status=400)

    model_map = {
        "status": Status,
        "type": Type,
        "category": Category,
        "subcategory": Subcategory,
    }

    model = model_map.get(model_name)
    
    if not model:
        return JsonResponse({"error": "Неверная модель"}, status=400)

    obj = get_object_or_404(model, pk=pk)
    if model_name == "subcategory":
        if model.objects.filter(name__iexact=name.lower().strip(), category__id=data.get("category_id")).exists():
            category = Category.objects.get(id=data.get("category_id"))
            return JsonResponse({
                                    "error": f"Запись с таким именем '{name}' в категории '{category.name}' уже существует в таблице {model_name}"},
                                status=400)
    elif model.objects.filter(name__iexact=name.lower().strip()).exists():
        return JsonResponse({"error": f"Запись с таким именем '{name}' уже существует в таблице {model_name}"},
                            status=400)

    obj.name = name

    if model_name == "subcategory":
        category_id = data.get("category_id")
        
        if category_id:
            obj.category_id = category_id

    obj.save()
    return JsonResponse({"id": obj.id, "name": obj.name})


@require_http_methods(["POST"])
def directory_delete(request, model_name, pk):
    model_map = {
        "status": Status,
        "type": Type,
        "category": Category,
        "subcategory": Subcategory,
    }

    model = model_map.get(model_name)
    
    if not model:
        return JsonResponse({"error": "Неверная модель"}, status=400)

    obj = get_object_or_404(model, pk=pk)
    obj.delete()
    return JsonResponse({"success": True})
