from django.shortcuts import render, get_object_or_404, redirect
from django.core.paginator import Paginator
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth.models import User
from .models import Client, Washer, Box, Service, Order
from .forms import WasherCreationForm, OrderForm

def washer_list(request):
    """Список всех мойщиков"""
    washers = Washer.objects.select_related('user').order_by('user__last_name')
    paginator = Paginator(washers, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    return render(request, 'core/washer_list.html', {'page_obj': page_obj})

@login_required
def washer_detail(request, pk):
    """Детальная информация о мойщике"""
    washer = get_object_or_404(Washer.objects.select_related('user'), pk=pk)
    orders = Order.objects.filter(washer=washer).order_by('-appointment_time')[:10]
    return render(request, 'core/washer_detail.html', {
        'washer': washer,
        'orders': orders
    })

@login_required
def washer_create(request):
    """Создание нового мойщика"""
    if request.method == 'POST':
        form = WasherCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            Washer.objects.create(
                user=user,
                position=form.cleaned_data['position'],
                hire_date=request.POST.get('hire_date', '2024-01-01')
            )
            messages.success(request, 'Мойщик добавлен!')
            return redirect('washer_list')
    else:
        form = WasherCreationForm()
    return render(request, 'core/washer_form.html', {'form': form})

@login_required
def washer_edit(request, pk):
    """Редактирование мойщика"""
    washer = get_object_or_404(Washer, pk=pk)
    if request.method == 'POST':
        position = request.POST.get('position')
        is_busy = request.POST.get('is_busy') == 'on'
        if position:
            washer.position = position
            washer.is_busy = is_busy
            washer.save()
            messages.success(request, 'Данные мойщика обновлены.')
            return redirect('washer_detail', pk=washer.pk)
    return render(request, 'core/washer_edit.html', {'washer': washer})

@login_required
def create_order(request):
    """Создание нового заказа"""
    if request.method == 'POST':
        form = OrderForm(request.POST)
        if form.is_valid():
            order = form.save()
            if order.washer:
                order.washer.is_busy = True
                order.washer.save()
            if order.box:
                order.box.is_busy = True
                order.box.save()
            messages.success(request, f'Заказ #{order.id} успешно создан!')
            return redirect('order_detail', pk=order.pk)
    else:
        form = OrderForm()

    free_washers = Washer.objects.filter(is_busy=False)
    free_boxes = Box.objects.filter(is_busy=False, is_active=True)
    
    return render(request, 'core/order_form.html', {
        'form': form,
        'free_washers': free_washers,
        'free_boxes': free_boxes,
    })

@login_required
def order_detail(request, pk):
    """Детали заказа"""
    order = get_object_or_404(Order.objects.select_related(
        'client', 'service', 'washer', 'box'
    ), pk=pk)
    return render(request, 'core/order_detail.html', {'order': order})

def order_list(request):
    """Список всех заказов"""
    orders = Order.objects.select_related('client', 'service').order_by('-created_at')
    paginator = Paginator(orders, 15)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    return render(request, 'core/order_list.html', {'page_obj': page_obj})

def client_list(request):
    """Список клиентов"""
    clients = Client.objects.all().order_by('name')
    return render(request, 'core/client_list.html', {'clients': clients})

@login_required
def client_create(request):
    """Создание клиента"""
    if request.method == 'POST':
        name = request.POST.get('name')
        phone = request.POST.get('phone')
        car_number = request.POST.get('car_number')
        discount = request.POST.get('discount', 0)
        
        if name and phone:
            Client.objects.create(
                name=name,
                phone=phone,
                car_number=car_number,
                discount=float(discount)
            )
            messages.success(request, 'Клиент добавлен!')
            return redirect('client_list')
    
    return render(request, 'core/client_form.html')

def service_list(request):
    """Список услуг"""
    services = Service.objects.filter(is_active=True).order_by('name')
    return render(request, 'core/service_list.html', {'services': services})

@login_required
def service_create(request):
    """Создание услуги"""
    if request.method == 'POST':
        name = request.POST.get('name')
        description = request.POST.get('description')
        base_price = request.POST.get('base_price')
        duration_min = request.POST.get('duration_min')
        
        if name and base_price and duration_min:
            Service.objects.create(
                name=name,
                description=description,
                base_price=base_price,
                duration_min=int(duration_min)
            )
            messages.success(request, 'Услуга добавлена!')
            return redirect('service_list')
    
    return render(request, 'core/service_form.html')

def box_list(request):
    boxes = Box.objects.filter(is_active=True).order_by('box_number', 'place_number')
    
    # Рассчитываем статистику
    total = boxes.count()
    busy = boxes.filter(is_busy=True).count()
    free = total - busy
    
    return render(request, 'core/box_list.html', {
        'boxes': boxes,
        'total_boxes': total,
        'busy_boxes': busy,
        'free_boxes': free,
    })

@login_required
def box_create(request):
    """Создание бокса"""
    if request.method == 'POST':
        box_number = request.POST.get('box_number')
        place_number = request.POST.get('place_number')
        
        if box_number and place_number:
            Box.objects.create(
                box_number=int(box_number),
                place_number=int(place_number)
            )
            messages.success(request, 'Бокс добавлен!')
            return redirect('box_list')
    
    return render(request, 'core/box_form.html')