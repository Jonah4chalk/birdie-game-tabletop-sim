import json
from django.shortcuts import get_object_or_404, redirect, render
from .models import BirdCard, BirdCardTemplate, Board, BonusCard, BonusCardAddForm, EndRoundGoal, BoardUpdateForm, FoodJunction
from django.http import Http404, JsonResponse
from django.db import transaction
from django.views.generic.edit import UpdateView
from django.urls import reverse_lazy
from django import forms

# Create your views here.
from django.http import HttpResponseRedirect


def index(request):
    return render(request, "aviary/index.html", {})

def detail(request, bird_name):
    try:
        birdcard = BirdCard.objects.get(name=bird_name)
    except BirdCard.DoesNotExist:
        raise Http404("Detail: BirdCard does not exist")
    
    context = {"birdcard": birdcard}
    return render(request, "aviary/detail.html", context)

def board(request, pk):
    try:
        board = Board.objects.get(pk=pk)
    except Board.DoesNotExist:
        raise Http404("Board does not exist")
    context = {
        "board": board,
        "hand_cards": board.hand.order_by("name"),
    }
    return render(request, "aviary/board.html", context)

class BirdUpdateView(UpdateView):
    model = BirdCard
    fields = [
        "cached_food",
        "tucked_cards",
        "eggs"
    ]
    template_name_suffix = "_update"
    def get_success_url(self) -> str:
        board_pk = self.kwargs["board_id"]
        return reverse_lazy("board", kwargs={"pk": board_pk})
    
class BirdAddModelForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super(BirdAddModelForm, self).__init__(*args, **kwargs)
        field_name = kwargs.pop('board_slot', None)
        if field_name:
            for field in self.fields.copy():
                if field != field_name:
                    del self.fields[field]

    class Meta:
        model = Board
        exclude = ("end_of_round_1_goal", "end_of_round_2_goal", "end_of_round_3_goal", "end_of_round_4_goal", "bonus_cards")
    
class BirdAddView(UpdateView):
    model = Board
    form_class = BirdAddModelForm
    template_name = "aviary/bird_add.html"
    def get_success_url(self) -> str:
        board_pk = self.kwargs["pk"]
        return reverse_lazy("board", kwargs={"pk": board_pk})
    
class HandForm(forms.ModelForm):
    class Meta:
        model = Board
        fields = ['hand']

def create_board(request):
    new_board = Board.objects.create()
    return redirect('board', pk=new_board.pk)

def end_of_round_goals(request, pk):
    board = Board.objects.get(pk=pk)
    # update scores of goals before rendering
    for goal in [
        board.end_of_round_1_goal,
        board.end_of_round_2_goal,
        board.end_of_round_3_goal,
        board.end_of_round_4_goal
    ]:
        if goal:
            goal.score = goal.calculate_score(board)
            goal.save()
    return render(request, 'aviary/end_of_round_goals.html', {'board': board, 'EndRoundGoal': EndRoundGoal})

def update_end_of_round_goals(request):
    if request.method == 'POST':
        data = json.loads(request.body)
        rounds = data.get('rounds') # array of rounds to be edited
        goals = data.get('goals') # must be length 4 containing new goals for rounds 1-4
        board_id = data.get('board_id')

        try:
            board = Board.objects.get(pk=board_id)

            round_goals = (
                ('round-1', 0, 'end_of_round_1_goal'),
                ('round-2', 1, 'end_of_round_2_goal'),
                ('round-3', 2, 'end_of_round_3_goal'),
                ('round-4', 3, 'end_of_round_4_goal'),
            )
            for round_name, goal_index, field_name in round_goals:
                if round_name not in rounds:
                    continue
                goal = getattr(board, field_name)
                if goal is None:
                    goal = EndRoundGoal()
                    setattr(board, field_name, goal)
                goal.goal = EndRoundGoal.GOALS[goals[goal_index]]
                goal.score = goal.calculate_score(board)
                goal.save()

            board.save()
            return JsonResponse({
                'status': 'success',
                'goals': [
                    board.end_of_round_1_goal.goal if board.end_of_round_1_goal else "Goal Not Set",
                    board.end_of_round_2_goal.goal if board.end_of_round_2_goal else "Goal Not Set", 
                    board.end_of_round_3_goal.goal if board.end_of_round_3_goal else "Goal Not Set",
                    board.end_of_round_4_goal.goal if board.end_of_round_4_goal else "Goal Not Set"
                ],
                'scores': [
                    board.end_of_round_1_goal.score if board.end_of_round_1_goal else 0,
                    board.end_of_round_2_goal.score if board.end_of_round_2_goal else 0,
                    board.end_of_round_3_goal.score if board.end_of_round_3_goal else 0,
                    board.end_of_round_4_goal.score if board.end_of_round_4_goal else 0
                ]
            })

        except Exception as e:
            return JsonResponse({'status': 'error', 'message': str(e)}, status=400)

    return JsonResponse(
        {'status': 'error', 'message': 'Only POST requests are allowed.'},
        status=405,
    )

def bonus_cards(request, pk):
    board = Board.objects.get(pk=pk)

    # update scores of current bonus cards before rendering
    for card in board.bonus_cards.all():
        card.score = card.calculate_score(board)
        card.save()
    # render webpage
    return render(request, 'aviary/bonus_cards.html', {'board': board, 'BonusCard': BonusCard})

def add_bonus_card(request, pk):
    board = get_object_or_404(Board, pk=pk)
    if request.method == 'POST':
        form = BonusCardAddForm(request.POST)
        if form.is_valid():
            bonus_card = form.save()
            board.bonus_cards.add(bonus_card)
            return redirect('bonus_cards', pk=pk)
    else:
        form = BonusCardAddForm()
    return render(request, 'aviary/add_bonus_card.html', {'form': form, 'board': board})

def delete_bonus_card(request, board_pk, card_pk):
    board = get_object_or_404(Board, pk=board_pk)
    bonus_card = get_object_or_404(BonusCard, pk=card_pk)
    board.bonus_cards.remove(bonus_card)
    bonus_card.delete()
    return redirect('bonus_cards', pk=board_pk)


def _create_bird_from_template(template):
    bird = BirdCard.objects.create(
        name=template.name,
        nest_size=template.nest_size,
        nest_type=template.nest_type,
        wingspan=template.wingspan,
        feathers=template.feathers,
        ability_desc=template.ability_desc,
        ability_type=template.ability_type,
        direction_facing=template.direction_facing,
        first_food=template.first_food,
        second_food=template.second_food,
        third_food=template.third_food,
        costs_one_food=template.costs_one_food,
    )
    bird.habitats.set(template.habitats.all())

    foods = [bird.first_food, bird.second_food, bird.third_food]
    filtered_foods = [food for food in foods if food is not None]
    if template.costs_one_food:
        junction = FoodJunction.objects.create(card=bird)
        junction.food.add(filtered_foods[0])
    else:
        for food in filtered_foods:
            junction = FoodJunction.objects.create(card=bird)
            junction.food.add(food)

    return bird


@transaction.atomic
def play_bird_from_hand(request, pk):
    if request.method != "POST":
        return JsonResponse(
            {"status": "error", "message": "Only POST requests are allowed."},
            status=405,
        )

    try:
        data = json.loads(request.body)
    except (json.JSONDecodeError, UnicodeDecodeError):
        return JsonResponse(
            {"status": "error", "message": "Request body must be valid JSON."},
            status=400,
        )

    if not isinstance(data, dict):
        return JsonResponse(
            {"status": "error", "message": "Request body must be a JSON object."},
            status=400,
        )

    template_id = data.get("template_id")
    habitat = data.get("habitat")
    if not isinstance(template_id, int) or isinstance(template_id, bool):
        return JsonResponse(
            {"status": "error", "message": "A valid bird card is required."},
            status=400,
        )
    if habitat not in ("forest", "grassland", "wetland"):
        return JsonResponse(
            {"status": "error", "message": "A valid habitat is required."},
            status=400,
        )

    board = get_object_or_404(Board.objects.select_for_update(), pk=pk)
    template = board.hand.filter(pk=template_id).first()
    if template is None:
        return JsonResponse(
            {"status": "error", "message": "That bird card is not in this hand."},
            status=404,
        )
    if not template.habitats.filter(habitat_name__iexact=habitat).exists():
        return JsonResponse(
            {
                "status": "error",
                "message": f"This bird cannot live in the {habitat} habitat.",
            },
            status=422,
        )

    slot_fields = [f"{habitat}_{slot}" for slot in range(1, 6)]
    open_slot = next(
        (field for field in slot_fields if getattr(board, field) is None),
        None,
    )
    if open_slot is None:
        return JsonResponse(
            {"status": "error", "message": f"The {habitat} habitat is full."},
            status=409,
        )

    bird = _create_bird_from_template(template)
    setattr(board, open_slot, bird)
    board.save()
    board.hand.remove(template)

    return JsonResponse({"status": "success", "bird": bird.name})


def update_bonus_card(request):
    if request.method == 'POST':
        data = json.loads(request.body)
        board_pk = data.get('board_pk')
        card_pk = data.get('card_pk')
        board = get_object_or_404(Board, id=board_pk)
        bonus_card = get_object_or_404(BonusCard, id=card_pk)
        bonus_card.bonus = data.get('bonus')
        bonus_card.score = bonus_card.calculate_score(board)
        bonus_card.save()
        return JsonResponse({
            'status': 'success',
            'bonus_title': bonus_card.bonus,
            'bonus_description': BonusCard.BONUSES[bonus_card.bonus],
            'score': bonus_card.score
        })
    else:
        return JsonResponse({'status': 'error', 'message': 'Invalid request method: ' + request.method}, status=400)
    
def update_board(request, pk):
    board = get_object_or_404(Board, pk=pk)
    if request.method == 'POST':
        form = BoardUpdateForm(request.POST)
        if form.is_valid():
            for field, template in form.cleaned_data.items():
                # handle bird card
                # if bird card didn't change, a bird card should not be created
                original_bird = getattr(board, field, None)
                if template and original_bird and (template.name == original_bird.name):
                    continue
                elif not template and original_bird:
                    setattr(board, field, None)
                    original_bird.delete()
                elif not template:
                    continue
                else:
                    # otherwise, create a new bird card
                    new_bird = _create_bird_from_template(template)
                    # add the new bird card to the space on the board
                    setattr(board, field, new_bird)
            board.save()
            return HttpResponseRedirect(reverse_lazy("board", kwargs={"pk": pk}))
    else:
        form = BoardUpdateForm(initial={
            'forest_1': None if not board.forest_1 else BirdCardTemplate.objects.get(name=board.forest_1.name),
            'forest_2': None if not board.forest_2 else BirdCardTemplate.objects.get(name=board.forest_2.name),
            'forest_3': None if not board.forest_3 else BirdCardTemplate.objects.get(name=board.forest_3.name),
            'forest_4': None if not board.forest_4 else BirdCardTemplate.objects.get(name=board.forest_4.name),
            'forest_5': None if not board.forest_5 else BirdCardTemplate.objects.get(name=board.forest_5.name),
            'grassland_1': None if not board.grassland_1 else BirdCardTemplate.objects.get(name=board.grassland_1.name),
            'grassland_2': None if not board.grassland_2 else BirdCardTemplate.objects.get(name=board.grassland_2.name),
            'grassland_3': None if not board.grassland_3 else BirdCardTemplate.objects.get(name=board.grassland_3.name),
            'grassland_4': None if not board.grassland_4 else BirdCardTemplate.objects.get(name=board.grassland_4.name),
            'grassland_5': None if not board.grassland_5 else BirdCardTemplate.objects.get(name=board.grassland_5.name),
            'wetland_1': None if not board.wetland_1 else BirdCardTemplate.objects.get(name=board.wetland_1.name),
            'wetland_2': None if not board.wetland_2 else BirdCardTemplate.objects.get(name=board.wetland_2.name),
            'wetland_3': None if not board.wetland_3 else BirdCardTemplate.objects.get(name=board.wetland_3.name),
            'wetland_4': None if not board.wetland_4 else BirdCardTemplate.objects.get(name=board.wetland_4.name),
            'wetland_5': None if not board.wetland_5 else BirdCardTemplate.objects.get(name=board.wetland_5.name),
        })

    return render(request, 'aviary/update_board.html', {'form': form, 'board': board})

def edit_cube_count(request):
    if request.method == 'POST':
        data = json.loads(request.body)
        board_pk = data.get('board_id')
        action = data.get('action')
        value = data.get('value')
        board = get_object_or_404(Board, pk=board_pk)
        if action == 'play-a-bird':
            board.play_a_bird_cubes += value
        elif action == 'gain-food':
            board.gain_food_cubes += value
        elif action == 'lay-eggs':
            board.lay_eggs_cubes += value
        elif action == 'draw-bird-cards':
            board.draw_bird_cards_cubes += value
        else:
            return JsonResponse({'status': 'error', 'message': 'Invalid action'}, status=422)
        board.save()
        return JsonResponse({
            'status': 'success',
            'values': [
                board.play_a_bird_cubes,
                board.gain_food_cubes,
                board.lay_eggs_cubes,
                board.draw_bird_cards_cubes
            ]}
        )
    else:
        return JsonResponse({'status': 'error', 'message': 'Invalid request method: ' + request.method}, status=400)
        
def edit_nectar_count(request):
    if request.method == 'POST':
        data = json.loads(request.body)
        board_pk = data.get('board_id')
        habitat = data.get('habitat')
        value = data.get('value')
        board = get_object_or_404(Board, pk=board_pk)
        if habitat == 'forest':
            board.forest_nectar += value
        elif habitat == 'grassland':
            board.grassland_nectar += value
        elif habitat == 'wetland':
            board.wetland_nectar += value
        else:
            return JsonResponse({'status': 'error', 'message': 'Invalid habitat'}, status=422)
        board.save()
        return JsonResponse({
            'status': 'success',
            'values': [
                board.forest_nectar,
                board.grassland_nectar,
                board.wetland_nectar
            ]}
        )
    else:
        return JsonResponse({'status': 'error', 'message': 'Invalid request method: ' + request.method}, status=400)
    
def edit_hand(request, pk):
    board = get_object_or_404(Board, pk=pk)
    if request.method == "POST":
        form = HandForm(request.POST, instance=board)
        if form.is_valid():
            form.save()
            return redirect('board', pk=board.pk)
    else:
        form = HandForm(instance=board)
    return render(request, 'aviary/edit_hand.html', {'form': form, 'board': board})