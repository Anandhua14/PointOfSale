from decimal import Decimal

from django.contrib import messages
from django.db import transaction
from django.http import JsonResponse, Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_GET, require_http_methods

from .models import Table, MenuCategory, MenuItem, Order, OrderItem, Payment
from .serializers import (
    TableSerializer,
    MenuCategoryWithItemsSerializer,
    OrderSerializer,
    PaymentSerializer,
)


# -------------------- Template Views --------------------
@require_GET
def floor_plan(request):
    tables = Table.objects.order_by('number')
    return render(request, 'floor_plan.html', {'tables': tables})


@require_http_methods(["GET", "POST"])
def create_order_for_table(request, table_id):
    table = get_object_or_404(Table, id=table_id)
    if request.method == 'POST':
        items_data = {}
        for key, value in request.POST.items():
            if key.startswith('item_'):
                try:
                    menu_item_id = int(key.split('_', 1)[1])
                    qty = int(value)
                except ValueError:
                    continue
                if qty > 0:
                    items_data[menu_item_id] = qty
        if not items_data:
            messages.error(request, 'Please select at least one item.')
            return redirect('create_order', table_id=table.id)
        try:
            with transaction.atomic():
                order = Order.objects.create(table=table, status='active')
                for menu_item_id, qty in items_data.items():
                    menu_item = get_object_or_404(MenuItem, id=menu_item_id)
                    if not menu_item.available:
                        raise ValueError(f"Item '{menu_item.name}' is unavailable.")
                    OrderItem.objects.create(
                        order=order,
                        menu_item=menu_item,
                        quantity=qty,
                        price=menu_item.price,
                    )
                table.status = 'occupied'
                table.save()
            messages.success(request, f'Order {order.id} created for Table {table.number}.')
            return redirect('view_order', order_id=order.id)
        except ValueError as e:
            messages.error(request, str(e))
    categories = MenuCategory.objects.prefetch_related('items').all()
    return render(request, 'order.html', {
        'table': table,
        'order': None,
        'categories': categories,
    })


@require_http_methods(["GET"])
def view_order(request, order_id):
    order = get_object_or_404(Order.objects.prefetch_related('items__menu_item', 'table'), id=order_id)
    categories = MenuCategory.objects.prefetch_related('items').all()
    return render(request, 'order.html', {
        'table': order.table,
        'order': order,
        'categories': categories,
    })


@require_http_methods(["POST"])
def add_items(request, order_id):
    order = get_object_or_404(Order, id=order_id, status='active')
    items_data = {}
    for key, value in request.POST.items():
        if key.startswith('item_'):
            try:
                menu_item_id = int(key.split('_', 1)[1])
                qty = int(value)
            except ValueError:
                continue
            if qty > 0:
                items_data[menu_item_id] = qty
    if not items_data:
        messages.error(request, 'Please select at least one item to add.')
        return redirect('view_order', order_id=order.id)
    try:
        with transaction.atomic():
            for menu_item_id, qty in items_data.items():
                menu_item = get_object_or_404(MenuItem, id=menu_item_id)
                if not menu_item.available:
                    raise ValueError(f"Item '{menu_item.name}' is unavailable.")
                existing = order.items.filter(menu_item=menu_item).first()
                if existing:
                    existing.quantity += qty
                    existing.save()
                else:
                    OrderItem.objects.create(
                        order=order,
                        menu_item=menu_item,
                        quantity=qty,
                        price=menu_item.price,
                    )
        messages.success(request, 'Items added to order.')
    except ValueError as e:
        messages.error(request, str(e))
    return redirect('view_order', order_id=order.id)


@require_http_methods(["GET", "POST"])
def billing(request, order_id):
    order = get_object_or_404(Order.objects.prefetch_related('items__menu_item'), id=order_id)
    if request.method == 'POST':
        method = request.POST.get('payment_method')
        if method not in ['cash', 'card']:
            messages.error(request, 'Select a valid payment method.')
            return redirect('billing', order_id=order.id)
        if order.status == 'completed':
            messages.info(request, 'Order already completed.')
            return redirect('floor_plan')
        with transaction.atomic():
            Payment.objects.create(order=order, amount=order.total(), payment_method=method)
            order.status = 'completed'
            order.save()
            order.table.status = 'available'
            order.table.save()
        messages.success(request, 'Payment completed. Table released.')
        return redirect('floor_plan')
    return render(request, 'billing.html', {
        'order': order,
        'subtotal': order.subtotal(),
        'tax': order.tax(),
        'total': order.total(),
    })


@require_GET
def dashboard(request):
    active_orders = Order.objects.filter(status='active').prefetch_related('items__menu_item', 'table').order_by('-created_at')
    return render(request, 'dashboard.html', {'active_orders': active_orders})


# -------------------- JSON API Views --------------------
@require_GET
def api_tables(request):
    data = TableSerializer(Table.objects.order_by('number'), many=True).data
    return JsonResponse(data, safe=False)


@require_http_methods(["POST"])
def api_occupy_table(request, id):
    table = get_object_or_404(Table, id=id)
    table.status = 'occupied'
    table.save()
    return JsonResponse({'status': 'ok'})


@require_GET
def api_menu(request):
    categories = MenuCategory.objects.prefetch_related('items').all()
    data = MenuCategoryWithItemsSerializer(categories, many=True).data
    return JsonResponse(data, safe=False)


@require_http_methods(["POST"])
def api_create_order(request):
    try:
        import json
        payload = json.loads(request.body or '{}')
        table_id = payload.get('table_id')
        items = payload.get('items', {})  # {menu_item_id: quantity}
        if not table_id or not items:
            return JsonResponse({'detail': 'table_id and items required'}, status=400)
        table = get_object_or_404(Table, id=table_id)
        with transaction.atomic():
            order = Order.objects.create(table=table, status='active')
            for menu_item_id_str, qty in items.items():
                menu_item_id = int(menu_item_id_str)
                qty = int(qty)
                if qty <= 0:
                    continue
                menu_item = get_object_or_404(MenuItem, id=menu_item_id)
                if not menu_item.available:
                    return JsonResponse({'detail': f"Item '{menu_item.name}' unavailable"}, status=400)
                OrderItem.objects.create(order=order, menu_item=menu_item, quantity=qty, price=menu_item.price)
            table.status = 'occupied'
            table.save()
        return JsonResponse(OrderSerializer(order).data, status=201)
    except Exception as e:
        return JsonResponse({'detail': str(e)}, status=400)


@require_GET
def api_order_detail(request, id):
    order = get_object_or_404(Order.objects.prefetch_related('items__menu_item'), id=id)
    return JsonResponse(OrderSerializer(order).data)


@require_http_methods(["PUT"])
def api_add_items(request, id):
    import json
    order = get_object_or_404(Order, id=id, status='active')
    try:
        payload = json.loads(request.body or '{}')
        items = payload.get('items', {})
        if not items:
            return JsonResponse({'detail': 'items required'}, status=400)
        with transaction.atomic():
            for menu_item_id_str, qty in items.items():
                menu_item_id = int(menu_item_id_str)
                qty = int(qty)
                if qty <= 0:
                    continue
                menu_item = get_object_or_404(MenuItem, id=menu_item_id)
                if not menu_item.available:
                    return JsonResponse({'detail': f"Item '{menu_item.name}' unavailable"}, status=400)
                existing = order.items.filter(menu_item=menu_item).first()
                if existing:
                    existing.quantity += qty
                    existing.save()
                else:
                    OrderItem.objects.create(order=order, menu_item=menu_item, quantity=qty, price=menu_item.price)
        return JsonResponse(OrderSerializer(order).data)
    except Exception as e:
        return JsonResponse({'detail': str(e)}, status=400)


@require_http_methods(["POST"])
def api_complete_order(request, id):
    order = get_object_or_404(Order, id=id)
    if order.status == 'completed':
        return JsonResponse({'detail': 'Order already completed'}, status=400)
    with transaction.atomic():
        Payment.objects.create(order=order, amount=order.total(), payment_method='cash')
        order.status = 'completed'
        order.save()
        order.table.status = 'available'
        order.table.save()
    return JsonResponse({'status': 'ok'})


@require_http_methods(["POST"])
def api_payments(request):
    import json
    try:
        payload = json.loads(request.body or '{}')
        order_id = payload.get('order_id')
        method = payload.get('payment_method')
        if not order_id or method not in ['cash', 'card']:
            return JsonResponse({'detail': 'order_id and payment_method required'}, status=400)
        order = get_object_or_404(Order, id=order_id)
        if order.status == 'completed':
            return JsonResponse({'detail': 'Order already completed'}, status=400)
        with transaction.atomic():
            payment = Payment.objects.create(order=order, amount=order.total(), payment_method=method)
            order.status = 'completed'
            order.save()
            order.table.status = 'available'
            order.table.save()
        return JsonResponse(PaymentSerializer(payment).data, status=201)
    except Exception as e:
        return JsonResponse({'detail': str(e)}, status=400)


@require_GET
def view_bills(request):
    bills = (
        Order.objects.filter(status='completed')
        .select_related('table')
        # .prefetch_related('payments')
        # .order_by('-updated_at')
    )
    return render(request, 'bills.html', {'bills': bills})
@require_http_methods(["GET", "POST"])
def billing(request, order_id):
    order = get_object_or_404(Order.objects.prefetch_related('items__menu_item'), id=order_id)
    if request.method == 'POST':
        method = request.POST.get('payment_method')
        if method not in ['cash', 'card']:
            messages.error(request, 'Select a valid payment method.')
            return redirect('billing', order_id=order.id)
        if order.status == 'completed':
            messages.info(request, 'Order already completed.')
            return redirect('floor_plan')
        with transaction.atomic():
            Payment.objects.create(order=order, amount=order.total(), payment_method=method)
            order.status = 'completed'
            order.save()
            order.table.status = 'available'
            order.table.save()
        messages.success(request, 'Payment completed. Table released.')
        #  Redirect to printable bill
        return redirect('print_bill', order_id=order.id)
    return render(request, 'billing.html', {
        'order': order,
        'subtotal': order.subtotal(),
        'tax': order.tax(),
        'total': order.total(),
    })

from django.utils import timezone

@require_GET
def print_bill(request, order_id):
    order = get_object_or_404(
        Order.objects.prefetch_related('items__menu_item', 'table', 'payment'),
        id=order_id
    )
    if not hasattr(order, 'payment'):
        raise Http404("Payment not found for this order.")
    return render(request, 'print_bill.html', {
        'order': order,
        'payment': order.payment,
        'subtotal': order.subtotal(),
        'tax': order.tax(),
        'total': order.total(),
        'date': timezone.now(),
    })
