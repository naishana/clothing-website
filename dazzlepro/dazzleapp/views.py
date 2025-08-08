from django.shortcuts import render, redirect
from django.contrib.auth.models import User
from django.contrib.auth import login
from django.contrib.auth import authenticate, login
from django.contrib.auth import logout
from django.http import HttpResponse
from .models import *
from django.db import transaction
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.db.models import F, Sum



def show(request):
    return HttpResponse('heyy')
def html(request):
    return render(request,'main banner.html')



def signup_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')  # ✅ must match input field name
        password = request.POST.get('password')
        email    = request.POST.get('email')

        if User.objects.filter(username=username).exists():
            return render(request, 'signup.html', {'error': 'Username already exists'})

        with transaction.atomic():
            user = User.objects.create_user(username=username, password=password, email=email)
            Customer.objects.create(user=user)
            UserProfile.objects.create(user=user, role='customer')
            login(request, user)  # Optional: auto-login user

        return redirect('customer_dashboard')  # ✅ must match your URL name

    return render(request, 'signup.html')

def seller_login(request):
    if request.method == "POST":
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(request, username=username, password=password)

        if user is not None:
            try:
                profile = UserProfile.objects.get(user=user)
                if profile.role == 'seller':
                    login(request, user)
                    return redirect('seller_dashboard')  # ✅ Seller to dashboard
                else:
                    messages.error(request, "Only sellers can login here.")
                    return redirect('login_view')
            except UserProfile.DoesNotExist:
                messages.error(request, "User profile not found.")
                return redirect('login_view')
        else:
            messages.error(request, "Invalid username or password.")
            return redirect('login_view')

    return render(request, 'login_seller.html')  # ✅ Seller login page


@login_required
def sec_banner(request):
    shopforwomen = Product.objects.filter(is_shopforwomen=True)
    shopformen=Product.objects.filter(is_shopformen=True)
    shopforoffer=Product.objects.filter(is_shopforoffer=True)
    print(shopformen,"hellooooooooooooooooo")

    return render(request,'second banner.html', {
        'shopforwomen':shopforwomen,
        'shopformen':shopformen,
        'shopforoffer':shopforoffer
    })


def seller_signup(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        shop_name = request.POST['shop_name']
        shop_address = request.POST['shop_address']
        gst = request.POST['gst_number']

        user = User.objects.create_user(username=username, password=password)
        Seller.objects.create(user=user, shop_name=shop_name, shop_address=shop_address, gst_number=gst)
        UserProfile.objects.create(user=user, role='seller')

        return redirect('seller_login')
    return render(request, 'seller_signup.html')
    

@login_required
def seller_dashboard(request):
    seller = Seller.objects.get(user=request.user)
    shopforwomen = Product.objects.filter(is_shopforwomen=True)
    shopformen=Product.objects.filter(is_shopformen=True)
    shopforoffer=Product.objects.filter(is_shopforoffer=True)
    print(shopformen,"hellooooooooooooooooo")

    return render(request,'seller_dashboard.html', {
        'shopforwomen':shopforwomen,
        'shopformen':shopformen,
        'shopforoffer':shopforoffer,
        'seller':seller

    })

    # print(seller.shop_name, seller.shop_address, seller.gst_number)
    # return render(request, 'seller_dashboard.html', {'seller': seller})
@login_required
def sellers_add_to_cart(request, product_id):
    """
    Increment (or create) CartItem for current user.
    """
    product = get_object_or_404(Product, pk=product_id)
    item, created = CartItem.objects.get_or_create(
        user=request.user, product=product
    )
    if not created:
        item.quantity = F("quantity") + 1
        item.save(update_fields=["quantity"])

    messages.success(request, f"Added {product.name} to your cart.")
    return redirect("sellers_view_cart")


@login_required
def sellers_view_cart(request):
    """
    Render cart template expected by your HTML snippet.
    """
    items = (
        CartItem.objects
        .filter(user=request.user)
        .select_related("product")
        .annotate(subtotal=F("quantity") * F("product__price"))
    )
    total = items.aggregate(total=Sum("subtotal"))["total"] or 0

    return render(request, "seller_view_cart.html", {"items": items, "total": total})

@login_required
def seller_remove_from_cart(request, product_id):
    CartItem.objects.filter(user=request.user, product_id=product_id).delete()
    messages.warning(request, "Item removed from cart.")
    return redirect("sellers_view_cart")


@login_required
def seller_update_cart(request, product_id):
    if request.method != "POST":
        return redirect("sellers_view_cart")

    quantity = max(int(request.POST.get("quantity", 1)), 1)
    item = get_object_or_404(
        CartItem, user=request.user, product_id=product_id
    )
    item.quantity = quantity
    item.save()
    messages.info(request, "Quantity updated.")
    return redirect("sellers_view_cart")

@login_required
def seller_checkout_view(request):
    """
    Minimal checkout stub.
    """
    items = (
        CartItem.objects
        .filter(user=request.user)
        .select_related("product")
        .annotate(subtotal=F("quantity") * F("product__price"))
    )
    total = items.aggregate(total=Sum("subtotal"))["total"] or 0

    if request.method == "POST":
        # TODO: create Order model, payment flow, etc.
        items.delete()  # empty the cart
        messages.success(request, "Thanks for your purchase!")
        return redirect("seller_dashboard")

    return render(request, "seller_checkout.html", {"items": items, "total": total})


def user_login(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(request, username=username, password=password)

        if user is not None:
            try:
                profile = UserProfile.objects.get(user=user)
                if profile.role == 'customer':
                    login(request, user)
                    return redirect('customer_dashboard')  # ✅ Customer to second banner
                else:
                    messages.error(request, "Only customers can login here.")
                    return redirect('user_login')
            except UserProfile.DoesNotExist:
                messages.error(request, "User profile not found.")
                return redirect('user_login')
        else:
            messages.error(request, "Invalid username or password.")
            return redirect('customer_login')

    return render(request, 'user_login.html')  # ✅ Create this template


def user_logout(request):
    logout(request)
    messages.info(request, "You have been logged out.")
    return redirect('user_login')

@login_required
def add_to_cart(request, product_id):
    """
    Increment (or create) CartItem for current user.
    """
    product = get_object_or_404(Product, pk=product_id)
    item, created = CartItem.objects.get_or_create(
        user=request.user, product=product
    )
    if not created:
        item.quantity = F("quantity") + 1
        item.save(update_fields=["quantity"])

    messages.success(request, f"Added {product.name} to your cart.")
    return redirect("view_cart")


@login_required
def view_cart(request):
    """
    Render cart template expected by your HTML snippet.
    """
    items = (
        CartItem.objects
        .filter(user=request.user)
        .select_related("product")
        .annotate(subtotal=F("quantity") * F("product__price"))
    )
    total = items.aggregate(total=Sum("subtotal"))["total"] or 0

    return render(request, "view_cart.html", {"items": items, "total": total})


@login_required
def update_cart(request, product_id):
    if request.method != "POST":
        return redirect("view_cart")

    quantity = max(int(request.POST.get("quantity", 1)), 1)
    item = get_object_or_404(
        CartItem, user=request.user, product_id=product_id
    )
    item.quantity = quantity
    item.save()
    messages.info(request, "Quantity updated.")
    return redirect("view_cart")


@login_required
def remove_from_cart(request, product_id):
    CartItem.objects.filter(user=request.user, product_id=product_id).delete()
    messages.warning(request, "Item removed from cart.")
    return redirect("view_cart")



@login_required
def checkout_view(request):
    """
    Minimal checkout stub.
    """
    items = (
        CartItem.objects
        .filter(user=request.user)
        .select_related("product")
        .annotate(subtotal=F("quantity") * F("product__price"))
    )
    total = items.aggregate(total=Sum("subtotal"))["total"] or 0

    if request.method == "POST":
        # TODO: create Order model, payment flow, etc.
        items.delete()  # empty the cart
        messages.success(request, "Thanks for your purchase!")
        return redirect("customer_dashboard")

    return render(request, "checkout.html", {"items": items, "total": total})

@login_required
def about_page(request):
    return render(request, 'about.html')










