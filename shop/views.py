from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import F, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from cart.forms import CartAddProductForm
from orders.models import OrderItem
from .forms import ReviewForm
from .models import Category, Product, Review


def product_list(request, category_slug=None):
    category = None
    categories = Category.objects.all()
    products = Product.objects.filter(available=True).select_related('category').prefetch_related('images')

    if category_slug:
        category = get_object_or_404(Category, slug=category_slug)
        products = products.filter(category=category)

    # 1. Пошук за назвою або описом
    query = request.GET.get('q', '').strip()
    if query:
        products = products.filter(
            Q(title__icontains=query) | Q(description__icontains=query)
        )

    # 2. Фільтри (діапазон цін та наявність)
    min_price = request.GET.get('min_price', '').strip()
    max_price = request.GET.get('max_price', '').strip()
    in_stock = request.GET.get('in_stock')

    if min_price.isdigit():
        products = products.filter(price__gte=min_price)
    if max_price.isdigit():
        products = products.filter(price__lte=max_price)
    if in_stock == '1':
        products = products.filter(stock__gt=0)

    # 3. Сортування
    sort = request.GET.get('sort', '')
    if sort == 'price_asc':
        products = products.order_by('price')
    elif sort == 'price_desc':
        products = products.order_by('-price')
    elif sort == 'newest':
        products = products.order_by('-id')

    context = {
        'category': category,
        'categories': categories,
        'products': products,
        'query': query,
        'min_price': min_price,
        'max_price': max_price,
        'in_stock': in_stock,
        'sort': sort,
    }
    return render(request, 'shop/product/list.html', context)


def product_detail(request, id, slug):
    product = get_object_or_404(
        Product.objects.select_related('category').prefetch_related('images'),
        id=id,
        slug=slug,
        available=True
    )
    cart_product_form = CartAddProductForm()

    context = {
        'product': product,
        'cart_product_form': cart_product_form,
    }
    return render(request, 'shop/product/detail.html', context)



def get_product_reviews_context(request, product):
    sort = request.GET.get('sort', 'newest')
    if sort == 'helpful':
        reviews_qs = Review.objects.filter(product=product, is_approved=True).order_by(
            '-helpful_count', '-created'
        )
    else:
        sort = 'newest'
        reviews_qs = Review.objects.filter(product=product, is_approved=True).order_by('-created')

    paginator = Paginator(reviews_qs, 5)
    reviews_page = paginator.get_page(request.GET.get('page'))

    avg_rating = Review.average_for_product(product)
    has_purchase = False
    already_reviewed = False
    can_review = False
    form = None

    if request.user.is_authenticated:
        has_purchase = OrderItem.objects.filter(order__user=request.user, product=product).exists()
        already_reviewed = Review.objects.filter(user=request.user, product=product).exists()
        can_review = has_purchase and not already_reviewed

        if request.method == 'POST' and 'review_submit' in request.POST:
            if not has_purchase:
                messages.error(request, 'Залишати відгуки можна лише після покупки цього товару.')
            elif already_reviewed:
                messages.warning(request, 'Ви вже залишили відгук для цього товару.')
            else:
                form = ReviewForm(request.POST)
                if form.is_valid():
                    review = form.save(commit=False)
                    review.user = request.user
                    review.product = product
                    review.is_verified_purchase = True
                    review.is_approved = False
                    review.save()
                    messages.success(request, 'Відгук надіслано на модерацію.')
                    return True, None

        if can_review and form is None:
            form = ReviewForm()

    return False, {
        'reviews_page': reviews_page,
        'avg_rating': avg_rating,
        'reviews_count': reviews_qs.count(),
        'sort': sort,
        'review_form': form,
        'can_review': can_review,
        'already_reviewed': already_reviewed,
    }


@login_required
@require_POST
def review_helpful(request, review_id):
    review = get_object_or_404(Review, id=review_id, is_approved=True)
    if review.helpful_users.filter(pk=request.user.pk).exists():
        review.helpful_users.remove(request.user)
        Review.objects.filter(pk=review.pk, helpful_count__gt=0).update(
            helpful_count=F('helpful_count') - 1
        )
    else:
        review.helpful_users.add(request.user)
        Review.objects.filter(pk=review.pk).update(helpful_count=F('helpful_count') + 1)

    next_url = request.POST.get('next') or request.META.get('HTTP_REFERER') or '/'
    if not url_has_allowed_host_and_scheme(next_url, allowed_hosts={request.get_host()}):
        next_url = '/'  # захист від open redirect
    return redirect(next_url)


