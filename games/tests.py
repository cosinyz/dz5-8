from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from .models import Game, Review


class GameReviewApiTests(APITestCase):
    def setUp(self):
        self.game = Game.objects.create(title="Test game")
        self.url = reverse("game-reviews", kwargs={"game_pk": self.game.pk})

    def test_get_reviews_returns_only_reviews_for_game(self):
        review = Review.objects.create(game=self.game, text="Great game", rating=5)
        other_game = Game.objects.create(title="Another game")
        Review.objects.create(game=other_game, text="Another review", rating=3)

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 1)
        self.assertEqual(response.data["results"][0]["id"], review.id)

    def test_post_creates_review_for_game_in_url(self):
        response = self.client.post(
            self.url,
            {"text": "Good game", "rating": 4},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        review = Review.objects.get()
        self.assertEqual(review.game, self.game)
        self.assertEqual(review.text, "Good game")
        self.assertEqual(review.rating, 4)
        self.assertIn("created_at", response.data)

    def test_post_rejects_rating_outside_one_to_five(self):
        response = self.client.post(
            self.url,
            {"text": "Invalid rating", "rating": 6},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertFalse(Review.objects.exists())

    def test_reviews_for_missing_game_return_not_found(self):
        url = reverse("game-reviews", kwargs={"game_pk": self.game.pk + 1})

        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)