import json

from django.test import TestCase
from django.urls import reverse

from .models import BirdCard, BirdCardTemplate, Board, Food, FoodJunction, Habitat


class RootRedirectTests(TestCase):
    def test_root_redirects_to_aviary(self):
        response = self.client.get('/')

        self.assertRedirects(response, '/aviary/', fetch_redirect_response=False)


class PlayBirdFromHandTests(TestCase):
    def setUp(self):
        self.board = Board.objects.create()
        self.forest = Habitat.objects.create(habitat_name='Forest')
        self.worm = Food.objects.create(food_name='Worm')
        self.template = BirdCardTemplate.objects.create(
            name='Test Bird',
            ability_desc='A test ability',
            first_food=self.worm,
            costs_one_food=True,
        )
        self.template.habitats.add(self.forest)
        self.board.hand.add(self.template)
        self.url = reverse('play_bird_from_hand', args=[self.board.pk])

    def play_card(self, template_id, habitat='forest'):
        return self.client.post(
            self.url,
            data=json.dumps({'template_id': template_id, 'habitat': habitat}),
            content_type='application/json',
        )

    def test_playing_hand_card_fills_leftmost_empty_slot(self):
        first = BirdCard.objects.create(name='First Bird', ability_desc='First ability')
        second = BirdCard.objects.create(name='Second Bird', ability_desc='Second ability')
        setattr(self.board, 'forest_1', first)
        setattr(self.board, 'forest_2', second)
        self.board.save()

        response = self.client.get(reverse('board', args=[self.board.pk]))
        self.assertContains(response, 'Test Bird')
        self.assertContains(response, 'data-template-id="{}"'.format(self.template.pk))
        self.assertContains(response, 'class="ability-w"')
        self.assertContains(response, 'alt="worm"')

        response = self.play_card(self.template.pk)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()['status'], 'success')
        self.board.refresh_from_db()
        self.assertEqual(self.board.forest_1, first)
        self.assertEqual(self.board.forest_2, second)
        self.assertFalse(self.board.hand.filter(pk=self.template.pk).exists())
        played_bird = BirdCard.objects.get(pk=getattr(self.board, 'forest_3_id'))
        self.assertEqual(played_bird.name, 'Test Bird')
        self.assertTrue(played_bird.habitats.filter(pk=self.forest.pk).exists())
        food_junction = FoodJunction.objects.get(card=played_bird)
        self.assertTrue(food_junction.food.filter(pk=self.worm.pk).exists())

    def test_playing_into_full_habitat_preserves_hand_and_board(self):
        birds = [
            BirdCard.objects.create(name=f'Forest Bird {slot}', ability_desc='Ability')
            for slot in range(1, 6)
        ]
        for slot, bird in enumerate(birds, start=1):
            setattr(self.board, f'forest_{slot}', bird)
        self.board.save()

        response = self.play_card(self.template.pk)

        self.assertEqual(response.status_code, 409)
        self.board.refresh_from_db()
        self.assertTrue(self.board.hand.filter(pk=self.template.pk).exists())
        self.assertEqual([getattr(self.board, f'forest_{slot}') for slot in range(1, 6)], birds)
        self.assertEqual(BirdCard.objects.count(), 5)

    def test_cannot_play_bird_into_unsupported_habitat(self):
        response = self.play_card(self.template.pk, habitat='wetland')

        self.assertEqual(response.status_code, 422)
        self.assertIn('cannot live in the wetland habitat', response.json()['message'])
        self.board.refresh_from_db()
        self.assertTrue(self.board.hand.filter(pk=self.template.pk).exists())
        self.assertEqual(BirdCard.objects.count(), 0)

    def test_cannot_play_card_not_in_hand(self):
        other_card = BirdCardTemplate.objects.create(name='Other Bird')

        response = self.play_card(other_card.pk)

        self.assertEqual(response.status_code, 404)
        self.assertEqual(BirdCard.objects.count(), 0)


class UpdateBoardTests(TestCase):
    def test_cannot_edit_bird_into_unsupported_habitat(self):
        board = Board.objects.create()
        forest = Habitat.objects.create(habitat_name='Forest')
        template = BirdCardTemplate.objects.create(
            name='Forest Bird',
            ability_desc='A forest bird',
        )
        template.habitats.add(forest)

        response = self.client.post(
            reverse('update_board', args=[board.pk]),
            data={'grassland_1': template.pk},
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn('cannot live in grassland', response.context['form'].errors['grassland_1'][0])
        board.refresh_from_db()
        self.assertIsNone(board.grassland_1)
        self.assertEqual(BirdCard.objects.count(), 0)


class EditHandTests(TestCase):
    def test_cancel_link_returns_to_board(self):
        board = Board.objects.create()

        response = self.client.get(reverse('edit_hand', args=[board.pk]))
        board_url = reverse('board', args=[board.pk])

        self.assertContains(response, f'href="{board_url}"')
        self.assertContains(response, '>Cancel</a>')


class UpdateGoalsTests(TestCase):
    def test_non_post_request_returns_method_not_allowed(self):
        response = self.client.get(reverse('update_end_of_round_goals'))

        self.assertEqual(response.status_code, 405)
