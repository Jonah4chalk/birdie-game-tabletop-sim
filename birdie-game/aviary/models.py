from typing import Optional

from django import forms
from django.db import models
from django.core.validators import MaxValueValidator
from django.forms import ValidationError
from django.utils.translation import gettext_lazy as _

# Create your models here.

class Habitat(models.Model):
    id = models.AutoField(primary_key=True)
    habitat_name = models.CharField(max_length=9, default="forest")

    def __str__(self):
        return self.habitat_name
    
class Food(models.Model):
    id = models.AutoField(primary_key=True)
    food_name = models.CharField(max_length=6, default="default")

    def __str__(self):
        return self.food_name

class FoodJunction(models.Model):
    card = models.ForeignKey("BirdCard", on_delete=models.CASCADE)
    food = models.ManyToManyField(Food)

    def __str__(self):
        food_str = ""
        for f in self.food.all():
            food_str = food_str + f.food_name + " or "
        food_str = food_str[:-4]
        return self.card.name + " eats " + food_str
    
    class Meta:
        ordering = ['card__name']

class BirdCardTemplate(models.Model):
    """
    This is a template model for BirdCard.
    It is used to create BirdCard models with the uneditable fields that form said bird's identity.
    """
    # nest types
    NEST_TYPES = (
        ('g', 'Ground'),
        ('c', 'Cavity'),
        ('b', 'Bowl'),
        ('s', 'Stick'),
        ('n', 'None'),
        ('a', 'Star'),
    )

    # ability types
    ABILITY_TYPES = (
        ('w', 'White'),
        ('b', 'Brown'),
        ('t', 'Teal'),
        ('y', 'Yellow'),
        ('p', 'Pink'),
    )

    # direction facing
    FACING_DIRECTION = (
        ('r', 'Right'),
        ('l', 'Left'),
        ('f', 'Forward'),
    )
    
    name = models.CharField(max_length=50, default="Bird")
    nest_size = models.PositiveIntegerField(default=1, validators=[MaxValueValidator(6)])
    nest_type = models.CharField(max_length=1, choices=NEST_TYPES, default='n')
    wingspan = models.PositiveIntegerField(default=1)
    feathers = models.PositiveIntegerField(default=0, validators=[MaxValueValidator(9)])
    ability_desc = models.CharField(max_length=200, default="No ability")
    ability_type = models.CharField(max_length=1, choices=ABILITY_TYPES, default='w')
    direction_facing = models.CharField(max_length=1, choices=FACING_DIRECTION, default='f')
    habitats = models.ManyToManyField(Habitat)
    first_food = models.ForeignKey("Food", related_name="birdcard_template_first_food", default=None, on_delete=models.SET_NULL, null=True, blank=True)
    second_food = models.ForeignKey("Food", related_name="birdcard_template_second_food", default=None, on_delete=models.SET_NULL, null=True, blank=True)
    third_food = models.ForeignKey("Food", related_name="birdcard_template_third_food", default=None, on_delete=models.SET_NULL, null=True, blank=True)
    costs_one_food = models.BooleanField(default=False, help_text="Does this bird cost one food to play?")

    def __str__(self):
        return self.name
    
    class Meta:
        ordering = ['name']

    
# each field name should be the same as a field the BirdCard model
class BoardUpdateForm(forms.Form):
    forest_1 = forms.ModelChoiceField(queryset=BirdCardTemplate.objects.all().order_by("name"), required=False, label="Forest Bird 1")
    forest_2 = forms.ModelChoiceField(queryset=BirdCardTemplate.objects.all().order_by("name"), required=False, label="Forest Bird 2")
    forest_3 = forms.ModelChoiceField(queryset=BirdCardTemplate.objects.all().order_by("name"), required=False, label="Forest Bird 3")
    forest_4 = forms.ModelChoiceField(queryset=BirdCardTemplate.objects.all().order_by("name"), required=False, label="Forest Bird 4")
    forest_5 = forms.ModelChoiceField(queryset=BirdCardTemplate.objects.all().order_by("name"), required=False, label="Forest Bird 5")

    grassland_1 = forms.ModelChoiceField(queryset=BirdCardTemplate.objects.all().order_by("name"), required=False, label="Grassland Bird 1")
    grassland_2 = forms.ModelChoiceField(queryset=BirdCardTemplate.objects.all().order_by("name"), required=False, label="Grassland Bird 2")
    grassland_3 = forms.ModelChoiceField(queryset=BirdCardTemplate.objects.all().order_by("name"), required=False, label="Grassland Bird 3")
    grassland_4 = forms.ModelChoiceField(queryset=BirdCardTemplate.objects.all().order_by("name"), required=False, label="Grassland Bird 4")
    grassland_5 = forms.ModelChoiceField(queryset=BirdCardTemplate.objects.all().order_by("name"), required=False, label="Grassland Bird 5")

    wetland_1 = forms.ModelChoiceField(queryset=BirdCardTemplate.objects.all().order_by("name"), required=False, label="Wetland Bird 1")
    wetland_2 = forms.ModelChoiceField(queryset=BirdCardTemplate.objects.all().order_by("name"), required=False, label="Wetland Bird 2")
    wetland_3 = forms.ModelChoiceField(queryset=BirdCardTemplate.objects.all().order_by("name"), required=False, label="Wetland Bird 3")
    wetland_4 = forms.ModelChoiceField(queryset=BirdCardTemplate.objects.all().order_by("name"), required=False, label="Wetland Bird 4")
    wetland_5 = forms.ModelChoiceField(queryset=BirdCardTemplate.objects.all().order_by("name"), required=False, label="Wetland Bird 5")

    def clean(self):
        cleaned_data = super().clean()
        for field, template in list(cleaned_data.items()):
            if template and not template.habitats.filter(
                habitat_name__iexact=field.rsplit("_", 1)[0]
            ).exists():
                self.add_error(
                    field,
                    f"{template.name} cannot live in {field.rsplit('_', 1)[0]}.",
                )
        return cleaned_data

class BirdCard(models.Model):
    # nest types
    NEST_TYPES = (
        ('g', 'Ground'),
        ('c', 'Cavity'),
        ('b', 'Bowl'),
        ('s', 'Stick'),
        ('n', 'None'),
        ('a', 'Star'),
    )

    # ability types
    ABILITY_TYPES = (
        ('w', 'White'),
        ('b', 'Brown'),
        ('t', 'Teal'),
        ('y', 'Yellow'),
        ('p', 'Pink'),
    )

    # direction facing
    FACING_DIRECTION = (
        ('r', 'Right'),
        ('l', 'Left'),
        ('f', 'Forward'),
    )

    id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=50)
    nest_size = models.PositiveIntegerField(default=1, validators=[MaxValueValidator(6)])
    nest_type = models.CharField(max_length=1, choices=NEST_TYPES, default='n')
    wingspan = models.PositiveIntegerField(default=1)
    habitats = models.ManyToManyField(Habitat)
    feathers = models.PositiveIntegerField(default=0, validators=[MaxValueValidator(9)])
    ability_desc = models.CharField(max_length=200)
    ability_type = models.CharField(max_length=1, choices=ABILITY_TYPES, default='w')
    direction_facing = models.CharField(max_length=1, choices=FACING_DIRECTION, default='f')
    first_food = models.ForeignKey("Food", related_name="birdcard_first_food", on_delete=models.SET_NULL, default=None, null=True)
    second_food = models.ForeignKey("Food", related_name="birdcard_second_food", on_delete=models.SET_NULL, default=None, null=True)
    third_food = models.ForeignKey("Food", related_name="birdcard_third_food", on_delete=models.SET_NULL, default=None, null=True)
    costs_one_food = models.BooleanField(default=False, help_text="Does this bird cost one food to play?")
    eggs = models.PositiveIntegerField(default=0)
    cached_food = models.PositiveIntegerField(default=0)
    tucked_cards = models.PositiveIntegerField(default=0)

    def __str__(self):
        return self.name
    
    def clean(self):
        if self.eggs > self.nest_size:
            self.eggs = self.nest_size
        
    class Meta:
        ordering = ['name']

    
class EndRoundGoal(models.Model):
    GOALS = {
        'NG': 'No Goal',
        'EF': 'Eggs in Forest',
        'EG': 'Eggs in Grassland',
        'EW': 'Eggs in Wetland',
        'BF': 'Birds in Forest',
        'BG': 'Birds in Grassland',
        'BW': 'Birds in Wetland',
        'BFC': 'Food Cost of Played Birds',
        'WFC': 'Worms in Food Cost',
        'CWFC': 'Cherries and Wheat in Food Cost',
        'FRFC': 'Fish and Rats in Food Cost',
        'BTC': 'Birds with Tucked Cards',
        'BRB': 'Birds with Brown Power',
        'WHB': 'Birds with White or No Power',
        'ECVTY': 'Eggs in Cavity Nests',
        'EBWL': 'Eggs in Bowl Nests',
        'ESTK': 'Eggs in Stick Nests',
        'EGRD': 'Eggs in Ground Nests',
        'CVTYBE': 'Cavity Nest Birds with Eggs',
        'BWLBE': 'Bowl Nest Birds with Eggs',
        'STKBE': 'Stick Nest Birds with Eggs',
        'GRDBE': 'Ground Nest Birds with Eggs',
        'BNE': 'Birds with No Eggs',
        'BGTF': 'Birds worth <4 points',
        'BLTF': 'Birds worth >4 points',
        'FIPS': 'Food in Personal Supply',
        'BIH': 'Bird Cards in Hand',
        'SE': 'Sets of Eggs',
        'FC': 'Filled Columns',
        'BIAR': 'Birds in one Row',
        'PLAYB': 'Number of Played Birds',
        'BPR': 'Beaks Pointing Right',
        'BPL': 'Beaks Pointing Left',
        'CPLAYB': 'Cubes on \"Play a Bird\"',
    }
    id = models.AutoField(primary_key=True)
    goal = models.CharField(max_length=50, choices=GOALS.items(), default='No Goal')
    score = models.PositiveIntegerField(default=0, blank=True)

    def __str__(self):
        return self.goal
    
    def calculate_score(self, board):
        goal = self.GOALS.get(self.goal, self.goal)
        if self.goal in ('GEDBE', 'GRDBE'):
            goal = 'Ground Nest Birds with Eggs'
        birds = board.get_all_birds()

        habitat_goals = {
            'Eggs in Forest': board.get_forest_birds,
            'Eggs in Grassland': board.get_grassland_birds,
            'Eggs in Wetland': board.get_wetland_birds,
            'Birds in Forest': board.get_forest_birds,
            'Birds in Grassland': board.get_grassland_birds,
            'Birds in Wetland': board.get_wetland_birds,
        }
        if goal in habitat_goals:
            habitat = habitat_goals[goal]()
            return sum(bird.eggs for bird in habitat) if goal.startswith('Eggs') else len(habitat)

        if goal == 'No Goal':
            return 0
        if goal == 'Food Cost of Played Birds':
            cost = 0
            for bird in birds:
                food_choices = [
                    getattr(bird, 'first_food', None),
                    getattr(bird, 'second_food', None),
                    getattr(bird, 'third_food', None),
                ]
                food_choices = [food for food in food_choices if food is not None]
                if food_choices:
                    cost += 1 if getattr(bird, 'costs_one_food', False) else len(set(food.pk for food in food_choices))
                else:
                    cost += sum(
                        junction.food.count()
                        for junction in FoodJunction.objects.filter(card=bird)
                    )
            return cost

        food_goals = {
            'Worms in Food Cost': ('Worm',),
            'Cherries and Wheat in Food Cost': ('Cherry', 'Wheat'),
            'Fish and Rats in Food Cost': ('Fish', 'Rat'),
        }
        if goal in food_goals:
            terms = food_goals[goal]
            return sum(
                any(term in food_name for term in terms)
                for bird in birds
                for food_name in FoodJunction.objects.filter(card=bird).values_list('food__food_name', flat=True)
                if food_name is not None
            )

        simple_goals = {
            'Birds with Tucked Cards': lambda bird: bird.tucked_cards > 0,
            'Birds with Brown Power': lambda bird: bird.ability_type == 'b',
            'Birds with White or No Power': lambda bird: bird.ability_type in ('w', 'n'),
            'Birds with No Eggs': lambda bird: bird.eggs == 0,
            'Birds worth <4 points': lambda bird: bird.feathers < 4,
            'Birds worth >4 points': lambda bird: bird.feathers > 4,
            'Beaks Pointing Right': lambda bird: bird.direction_facing == 'r',
            'Beaks Pointing Left': lambda bird: bird.direction_facing == 'l',
        }
        if goal in simple_goals:
            return sum(simple_goals[goal](bird) for bird in birds)

        nest_goals = {
            'Eggs in Cavity Nests': ('c', True),
            'Eggs in Bowl Nests': ('b', True),
            'Eggs in Stick Nests': ('s', True),
            'Eggs in Ground Nests': ('g', True),
            'Cavity Nest Birds with Eggs': ('c', False),
            'Bowl Nest Birds with Eggs': ('b', False),
            'Stick Nest Birds with Eggs': ('s', False),
            'Ground Nest Birds with Eggs': ('g', False),
        }
        if goal in nest_goals:
            nest_type, count_eggs = nest_goals[goal]
            matching = (bird for bird in birds if bird.nest_type in (nest_type, 'a'))
            return sum(bird.eggs for bird in matching) if count_eggs else sum(bird.eggs > 0 for bird in matching)

        if goal == 'Bird Cards in Hand':
            return board.hand.count()
        if goal == 'Cubes on "Play a Bird"':
            return board.play_a_bird_cubes
        if goal == 'Food in Personal Supply':
            return 0
        if goal == 'Sets of Eggs':
            habitats = (board.get_forest_birds(), board.get_grassland_birds(), board.get_wetland_birds())
            return min(sum(bird.eggs for bird in habitat) for habitat in habitats)
        if goal == 'Filled Columns':
            habitats = (board.get_forest_birds(), board.get_grassland_birds(), board.get_wetland_birds())
            return min(len(habitat) for habitat in habitats)
        if goal == 'Birds in one Row':
            habitats = (board.get_forest_birds(), board.get_grassland_birds(), board.get_wetland_birds())
            return max(len(habitat) for habitat in habitats)
        if goal == 'Number of Played Birds':
            return len(birds)

        raise ValidationError("Invalid goal")

class BonusCard(models.Model):
    BONUSES = {
        'No Bonus': 'No Bonus',
        'Forester': 'Birds that can only live in the forest', #3-4: 4pts, 5: 8pts
        'Prairie Manager': 'Birds that can only live in the grassland', #2-3: 3pts, 4+: 8pts
        'Wetland Scientist': 'Birds that can only live in the wetland', #3-4: 3pts, 5: 7pts
        'Bird Feeder': 'Birds that eat wheat', # 5-7: 3pts, 8+: 7pts
        'Food Web Expert': 'Birds that can only eat worms', # 2pts per bird
        'Fishery Manager': 'Birds that eat fish', # 2-3: 3pts, 4: 8pts
        'Omnivore Expert': 'Birds that eat wild', # 2pts per bird
        'Rodentologist': 'Birds that eat rats', # 2pts per bird
        'Viticulturalist': 'Birds that eat cherries', # 2-3: 3pts, 4+: 7pts 
        'Anatomist': 'Birds with body parts in their names', # 2-3: 3pts, 4+: 7pts
        'Cartographer': 'Birds with geographic terms in their names', # 2-3: 3pts, 4+: 7pts
        'Historian': 'Birds named after a person', # 2pts per bird
        'Photographer': 'Birds with a color in their name', # 4-5: 3, 6+: 6pts
        'Breeding Manager': 'Birds that have at least 4 eggs', # 1pt per bird
        'Oologist': 'Birds that have at least 1 egg', # 7-8: 3pts, 9+: 6pts
        'Enclosure Builder': 'Birds with ground nests', # 4-5: 4pts, 6+: 7pts
        'Nest Box Builder': 'Birds with cavity nests', # 4-5: 4pts, 6+: 7pts
        'Platform Builder': 'Birds with stick nests', # 4-5: 4pts, 6+: 7pts
        'Wildlife Gardener': 'Birds with bowl nests', # 4-5: 4pts, 6+: 7pts
        'Backyard Birder': 'Birds worth less than 4 points', # 5-6: 3pts, 7+: 6pts
        'Passerine Specialist': 'Birds with wingspan 30cm or less', # 4-5: 3pts, 6+: 6pts
        'Large Bird Specialist': 'Birds with wingspan more than 65cm', # 4-5: 3pts, 6+: 6pts
        'Bird Counter': 'Birds with a tucking power', # 2pts per bird
        'Falconer': 'Birds with a death power', # 2pts per bird
        'Ecologist': 'Birds in your habitat with the fewest birds', # 2pts per bird
        'Visionary Leader': 'Bird cards in hand at the end of the game', # 5-7: 4pts, 8+: 7pts
    }
    id = models.AutoField(primary_key=True)
    bonus = models.CharField(max_length=50, choices=BONUSES.items(), default='No Bonus')
    score = models.PositiveIntegerField(default=0)

    def __str__(self):
        return self.bonus
    
    def calculate_score(self, board):
        score = 0
        count = 0
        if self.bonus == 'No Bonus':
            return 0
        elif self.bonus == 'Forester' or self.bonus == 'Birds that can only live in the forest':
            forest = Habitat.objects.get(habitat_name='Forest')
            grassland = Habitat.objects.get(habitat_name='Grassland')
            wetland = Habitat.objects.get(habitat_name='Wetland')
            for bird in board.get_forest_birds():
                if bird.habitats.filter(habitat_name=forest.habitat_name).exists() and not bird.habitats.filter(habitat_name=grassland.habitat_name).exists() and not bird.habitats.filter(habitat_name=wetland.habitat_name).exists():
                    count += 1
            if count >= 5:
                score += 8
            elif count >= 3:
                score += 4
        elif self.bonus == 'Prairie Manager' or self.bonus == 'Birds that can only live in the grassland':
            forest = Habitat.objects.get(habitat_name='Forest')
            grassland = Habitat.objects.get(habitat_name='Grassland')
            wetland = Habitat.objects.get(habitat_name='Wetland')
            for bird in board.get_grassland_birds():
                if bird.habitats.filter(habitat_name=grassland.habitat_name).exists() and not bird.habitats.filter(habitat_name=forest.habitat_name).exists() and not bird.habitats.filter(habitat_name=wetland.habitat_name).exists():
                    count += 1
            if count >= 5:
                score += 8
            elif count >= 2:
                score += 3
        elif self.bonus == 'Wetland Scientist' or self.bonus == 'Birds that can only live in the wetland':
            forest = Habitat.objects.get(habitat_name='Forest')
            grassland = Habitat.objects.get(habitat_name='Grassland')
            wetland = Habitat.objects.get(habitat_name='Wetland')
            for bird in board.get_wetland_birds():
                if bird.habitats.filter(habitat_name=wetland.habitat_name).exists() and not bird.habitats.filter(habitat_name=forest.habitat_name).exists() and not bird.habitats.filter(habitat_name=grassland.habitat_name).exists():
                    count += 1
            if count >= 5:
                score += 7
            elif count >= 3:
                score += 3
        elif self.bonus == 'Bird Feeder' or self.bonus == 'Birds that eat wheat':
            for bird in board.get_all_birds():
                if FoodJunction.objects.filter(card=bird, food__food_name='Wheat').exists():
                    count += 1
            if count >= 8:
                score += 7
            elif count >= 5:
                score += 3
        elif self.bonus == 'Food Web Expert' or self.bonus == 'Birds that can only eat worms':
            for bird in board.get_all_birds():
                if FoodJunction.objects.filter(card=bird, food__food_name='Worm').exists() and not FoodJunction.objects.filter(card=bird, food__food_name='Fish').exists() and not FoodJunction.objects.filter(card=bird, food__food_name='Cherry').exists() and not FoodJunction.objects.filter(card=bird, food__food_name='Rat').exists() and not FoodJunction.objects.filter(card=bird, food__food_name='Nectar').exists() and not FoodJunction.objects.filter(card=bird, food__food_name='Wheat').exists() and not FoodJunction.objects.filter(card=bird, food__food_name='Wild').exists():
                    count += 1
            score += count * 2
        elif self.bonus == 'Fishery Manager' or self.bonus == 'Birds that eat fish':
            for bird in board.get_all_birds():
                if FoodJunction.objects.filter(card=bird, food__food_name='Fish').exists():
                    count += 1
            if count >= 4:
                score += 8
            elif count >= 2:
                score += 3
        elif self.bonus == 'Omnivore Expert' or self.bonus == 'Birds that eat wild':
            for bird in board.get_all_birds():
                if FoodJunction.objects.filter(card=bird, food__food_name='Wild').exists():
                    count += 1
            score += count * 2
        elif self.bonus == 'Rodentologist' or self.bonus == 'Birds that eat rats':
            for bird in board.get_all_birds():
                if FoodJunction.objects.filter(card=bird, food__food_name='Rat').exists():
                    count += 1
            score += count * 2
        elif self.bonus == 'Viticulturalist' or self.bonus == 'Birds that eat cherries':
            for bird in board.get_all_birds():
                if FoodJunction.objects.filter(card=bird, food__food_name='Cherry').exists():
                    count += 1
            if count >= 4:
                score += 7
            elif count >= 2:
                score += 3
        elif self.bonus == 'Anatomist' or self.bonus == 'Birds with body parts in their names':
            for bird in board.get_all_birds():
                if 'back' in bird.name.lower() or 'beak' in bird.name.lower() or 'belly' in bird.name.lower() or 'bill' in bird.name.lower() or 'breast' in bird.name.lower() or 'cap' in bird.name.lower() or 'chin' in bird.name.lower() or 'collar' in bird.name.lower() or 'crest' in bird.name.lower() or 'crown' in bird.name.lower() or 'eye' in bird.name.lower() or 'face' in bird.name.lower() or 'head' in bird.name.lower() or 'leg' in bird.name.lower() or 'neck' in bird.name.lower() or 'rump' in bird.name.lower() or 'shoulder' in bird.name.lower() or 'throat' in bird.name.lower() or 'toe' in bird.name.lower() or 'wing' in bird.name.lower():
                    count += 1
            if count >= 4:
                score += 7
            elif count >= 2:
                score += 3
        elif self.bonus == 'Cartographer' or self.bonus == 'Birds with geographic terms in their names':
            for bird in board.get_all_birds():
                if 'american' in bird.name.lower() or 'atlantic' in bird.name.lower() or 'baltimore' in bird.name.lower() or 'california' in bird.name.lower() or 'canada' in bird.name.lower() or 'carolina' in bird.name.lower() or 'chihuahua' in bird.name.lower() or 'eastern' in bird.name.lower() or 'inca' in bird.name.lower() or 'kentucky' in bird.name.lower() or 'mississippi' in bird.name.lower() or 'mountain' in bird.name.lower() or 'northern' in bird.name.lower() or 'sandhill' in bird.name.lower() or 'savannah' in bird.name.lower() or 'western' in bird.name.lower() or 'eurasian' in bird.name.lower() or 'european' in bird.name.lower() or 'corsican' in bird.name.lower() or 'moor' in bird.name.lower() or 'prairie' in bird.name.lower():
                    count += 1
            if count >= 4:
                score += 7
            elif count >= 2:
                score += 3
        elif self.bonus == 'Historian' or self.bonus == 'Birds named after a person':
            for bird in board.get_all_birds():
                if '\'s' in bird.name:
                    count += 1
            score += count * 2
        elif self.bonus == 'Photographer' or self.bonus == 'Birds with a color in their name':
            for bird in board.get_all_birds():
                if 'ash' in bird.name.lower() or 'black' in bird.name.lower() or 'blue' in bird.name.lower() or 'brown' in bird.name.lower() or 'bronze' in bird.name.lower() or 'cerulean' in bird.name.lower() or 'chestnut' in bird.name.lower() or 'ferruginous' in bird.name.lower() or 'gold' in bird.name.lower() or 'gray' in bird.name.lower() or 'green' in bird.name.lower() or 'indigo' in bird.name.lower() or 'lazuli' in bird.name.lower() or 'purple' in bird.name.lower() or 'red' in bird.name.lower() or 'rose' in bird.name.lower() or 'roseate' in bird.name.lower() or 'ruby' in bird.name.lower() or 'ruddy' in bird.name.lower() or 'rufous' in bird.name.lower() or 'snowy' in bird.name.lower() or 'white' in bird.name.lower() or 'yellow' in bird.name.lower():
                    count += 1
            if count >= 6:
                score += 6
            elif count >= 4:
                score += 3
        elif self.bonus == 'Breeding Manager' or self.bonus == 'Birds that have at least 4 eggs':
            for bird in board.get_all_birds():
                if bird.eggs >= 4:
                    count += 1
            score += count
        elif self.bonus == 'Oologist' or self.bonus == 'Birds that have at least 1 egg':
            for bird in board.get_all_birds():
                if bird.eggs >= 1:
                    count += 1
            if count >= 9:
                score += 6
            elif count >= 7:
                score += 3
        elif self.bonus == 'Enclosure Builder' or self.bonus == 'Birds with ground nests':
            for bird in board.get_all_birds():
                if bird.nest_type == 'g' or bird.nest_type == 'a':
                    count += 1
            if count >= 6:
                score += 7
            elif count >= 4:
                score += 4
        elif self.bonus == 'Nest Box Builder' or self.bonus == 'Birds with cavity nests':
            for bird in board.get_all_birds():
                if bird.nest_type == 'c' or bird.nest_type == 'a':
                    count += 1
            if count >= 6:
                score += 7
            elif count >= 4:
                score += 4
        elif self.bonus == 'Platform Builder' or self.bonus == 'Birds with stick nests':
            for bird in board.get_all_birds():
                if bird.nest_type == 's' or bird.nest_type == 'a':
                    count += 1
            if count >= 6:
                score += 7
            elif count >= 4:
                score += 4
        elif self.bonus == 'Wildlife Gardener' or self.bonus == 'Birds with bowl nests':
            for bird in board.get_all_birds():
                if bird.nest_type == 'b' or bird.nest_type == 'a':
                    count += 1
            if count >= 6:
                score += 7
            elif count >= 4:
                score += 4
        elif self.bonus == 'Backyard Birder' or self.bonus == 'Birds worth less than 4 points':
            for bird in board.get_all_birds():
                if bird.feathers < 4:
                    count += 1
            if count >= 7:
                score += 6
            elif count >= 5:
                score += 3
        elif self.bonus == 'Passerine Specialist' or self.bonus == 'Birds with wingspan 30cm or less':
            for bird in board.get_all_birds():
                if bird.wingspan <= 30:
                    count += 1
            if count >= 6:
                score += 6
            elif count >= 4:
                score += 3
        elif self.bonus == 'Large Bird Specialist' or self.bonus == 'Birds with wingspan more than 65cm':
            for bird in board.get_all_birds():
                if bird.wingspan >= 65:
                    count += 1
            if count >= 6:
                score += 6
            elif count >= 4:
                score += 3
        elif self.bonus == 'Bird Counter' or self.bonus == 'Birds with a tucking power':
            for bird in board.get_all_birds():
                if "[Tucky]" in bird.ability_desc:
                    count += 1
            score += count * 2
        elif self.bonus == 'Falconer' or self.bonus == 'Birds with a death power':
            for bird in board.get_all_birds():
                if "[Death]" in bird.ability_desc:
                    count += 1
            score += count * 2
        elif self.bonus == 'Ecologist' or self.bonus == 'Birds in your habitat with the fewest birds':
            forest_birds = board.get_forest_birds()
            grassland_birds = board.get_grassland_birds()
            wetland_birds = board.get_wetland_birds()
            count = min(len(forest_birds), len(grassland_birds), len(wetland_birds))
            score += count * 2
        elif self.bonus == 'Visionary Leader' or self.bonus == 'Bird cards in hand at the end of the game':
            count = board.hand.count()
            if count >= 8:
                score += 7
            elif count >= 5:
                score += 4
        else:
            raise ValidationError("Invalid bonus")
        return score
    
class BonusCardAddForm(forms.ModelForm):
    class Meta:
        model = BonusCard
        fields = ['bonus']

class Board(models.Model):
    forest_nectar = models.PositiveIntegerField(default=0)
    forest_1 = models.ForeignKey("BirdCard", related_name="Forest1", on_delete=models.SET_NULL, null=True, blank=True)
    forest_2 = models.ForeignKey("BirdCard", related_name="Forest2", on_delete=models.SET_NULL, null=True, blank=True)
    forest_3 = models.ForeignKey("BirdCard", related_name="Forest3", on_delete=models.SET_NULL, null=True, blank=True)
    forest_4 = models.ForeignKey("BirdCard", related_name="Forest4", on_delete=models.SET_NULL, null=True, blank=True)
    forest_5 = models.ForeignKey("BirdCard", related_name="Forest5", on_delete=models.SET_NULL, null=True, blank=True)
    grassland_nectar = models.PositiveIntegerField(default=0)
    grassland_1 = models.ForeignKey("BirdCard", related_name="Grassland1", on_delete=models.SET_NULL, null=True, blank=True)
    grassland_2 = models.ForeignKey("BirdCard", related_name="Grassland2", on_delete=models.SET_NULL, null=True, blank=True)
    grassland_3 = models.ForeignKey("BirdCard", related_name="Grassland3", on_delete=models.SET_NULL, null=True, blank=True)
    grassland_4 = models.ForeignKey("BirdCard", related_name="Grassland4", on_delete=models.SET_NULL, null=True, blank=True)
    grassland_5 = models.ForeignKey("BirdCard", related_name="Grassland5", on_delete=models.SET_NULL, null=True, blank=True)
    wetland_nectar = models.PositiveIntegerField(default=0)
    wetland_1 = models.ForeignKey("BirdCard", related_name="Wetland1", on_delete=models.SET_NULL, null=True, blank=True)
    wetland_2 = models.ForeignKey("BirdCard", related_name="Wetland2", on_delete=models.SET_NULL, null=True, blank=True)
    wetland_3 = models.ForeignKey("BirdCard", related_name="Wetland3", on_delete=models.SET_NULL, null=True, blank=True)
    wetland_4 = models.ForeignKey("BirdCard", related_name="Wetland4", on_delete=models.SET_NULL, null=True, blank=True)
    wetland_5 = models.ForeignKey("BirdCard", related_name="Wetland5", on_delete=models.SET_NULL, null=True, blank=True)
    end_of_round_1_goal = models.ForeignKey("EndRoundGoal", related_name="EndRoundGoal1", on_delete=models.SET_NULL, null=True, blank=True)
    end_of_round_2_goal = models.ForeignKey("EndRoundGoal", related_name="EndRoundGoal2", on_delete=models.SET_NULL, null=True, blank=True)
    end_of_round_3_goal = models.ForeignKey("EndRoundGoal", related_name="EndRoundGoal3", on_delete=models.SET_NULL, null=True, blank=True)
    end_of_round_4_goal = models.ForeignKey("EndRoundGoal", related_name="EndRoundGoal4", on_delete=models.SET_NULL, null=True, blank=True)
    bonus_cards = models.ManyToManyField("BonusCard", related_name="bonus_cards", blank=True)
    play_a_bird_cubes = models.PositiveIntegerField(default=0)
    gain_food_cubes = models.PositiveIntegerField(default=0)
    lay_eggs_cubes = models.PositiveIntegerField(default=0)
    draw_bird_cards_cubes = models.PositiveIntegerField(default=0)
    hand = models.ManyToManyField(BirdCardTemplate)
    total_score = models.PositiveIntegerField(default=0)

    def __str__(self):
        return f"Board {self.pk}"

    def save(self, *args, **kwargs):
        self.play_a_bird_cubes = max(0, min(8, self.play_a_bird_cubes))
        self.gain_food_cubes = max(0, min(8, self.gain_food_cubes))
        self.lay_eggs_cubes = max(0, min(8, self.lay_eggs_cubes))
        self.draw_bird_cards_cubes = max(0, min(8, self.draw_bird_cards_cubes))
        super().save(*args, **kwargs)

    def get_all_birds(self):
        return list(filter(None, [
            self.forest_1, self.forest_2, self.forest_3, self.forest_4, self.forest_5,
            self.grassland_1, self.grassland_2, self.grassland_3, self.grassland_4, self.grassland_5,
            self.wetland_1, self.wetland_2, self.wetland_3, self.wetland_4, self.wetland_5
        ]))

    def get_forest_birds(self):
        return list(filter(None, [
            self.forest_1, self.forest_2, self.forest_3, self.forest_4, self.forest_5
        ]))

    def get_grassland_birds(self):
        return list(filter(None, [
            self.grassland_1, self.grassland_2, self.grassland_3, self.grassland_4, self.grassland_5
        ]))

    def get_wetland_birds(self):
        return list(filter(None, [
            self.wetland_1, self.wetland_2, self.wetland_3, self.wetland_4, self.wetland_5
        ]))

    def calculate_total_score(self):
        bird_score = sum(
            bird.feathers + bird.eggs + bird.cached_food + bird.tucked_cards
            for bird in self.get_all_birds()
        )
        bonus_score = sum(card.score for card in self.bonus_cards.all())
        goal_score = sum(
            goal.score
            for goal in (
                self.end_of_round_1_goal,
                self.end_of_round_2_goal,
                self.end_of_round_3_goal,
                self.end_of_round_4_goal,
            )
            if goal is not None
        )
        return bird_score + bonus_score + goal_score