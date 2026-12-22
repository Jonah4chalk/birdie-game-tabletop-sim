from aviary.models import BirdCard, BirdCardTemplate, FoodJunction
from django import template
register = template.Library()
from django.http import Http404

@register.inclusion_tag("../templates/aviary/birdcard.html")
def card_info(bird_pk):
    try:
        birdcard = BirdCard.objects.get(pk=bird_pk)
    except BirdCard.DoesNotExist:
        return {
            "bird": None,
            "food": []
        }
    food = []
    try:
        q = FoodJunction.objects.filter(card_id=birdcard.id)
        for row in q:
            options = []
            for f in row.food.all():
                options.append(f.food_name)
            food.append(options)
    except FoodJunction.DoesNotExist:
        # do nothing
        pass
    return {
        "bird": birdcard,
        "food": food
    }


@register.inclusion_tag("../templates/aviary/birdcard.html")
def hand_card_info(bird_template: BirdCardTemplate):
    foods = [
        food.food_name
        for food in (
            bird_template.first_food,
            bird_template.second_food,
            bird_template.third_food,
        )
        if food is not None
    ]
    if bird_template.costs_one_food:
        food_groups = [foods] if foods else []
    else:
        food_groups = [[food] for food in foods]

    return {
        "bird": bird_template,
        "food": food_groups,
    }
    