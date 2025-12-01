from django import template
from django.template.defaulttags import register as range_register


from shop.models import Category, Review, FavoriteProducts

register = template.Library()


@register.simple_tag()
def get_subcategories(category):
    return Category.objects.filter(parent=category)

@register.simple_tag()
def get_sorted():
    sorters = [
        {
            'title': 'Цена',
            'sorters': [
                ('price', 'по возрастанию'),
                ('-price', 'по убыванию')
            ]
        },
        {
            'title': 'Цвет',
            'sorters': [
                ('color', 'от А до Я'),
                ('-color', 'от Я до А')
            ]
        },
        {
            'title': 'Размер',
            'sorters': [
                ('size', 'по возрастанию'),
                ('-size', 'по убыванию')
            ]
        }
    ]
    return sorters


@range_register.filter
def get_positive_range(value):
    return range(int(value))

@range_register.filter
def get_negative_range(value):
    return range(5 - int(value))





@range_register.filter
def get_objective_positive_range(product):
    marks = Review.objects.filter(product_id=product.pk).values('grade')
    s = 0
    cnt = 0
    avg = 0
    for mark in list(marks):
        s += int(mark['grade'])
        cnt += 1
    if cnt != 0:
        avg = s // cnt
    return range(avg)

@range_register.filter
def get_objective_negative_range(product):
    marks = Review.objects.filter(product_id=product.pk).values('grade')
    s = 0
    cnt = 0
    avg = 0
    for mark in list(marks):
        s += int(mark['grade'])
        cnt += 1
    if cnt != 0:
        avg = s // cnt
        
    if avg != 0:
        return range(5 - avg)
    
    
""" add_favorite """

@register.simple_tag()
def get_favorite_products(user):
    fav = FavoriteProducts.objects.filter(user=user)
    products = [i.product for i in fav]
    return products



