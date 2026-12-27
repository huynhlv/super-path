import json

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from sucore.hashids import decode_id, encode_id


class HashidsTests(TestCase):
    def test_round_trip_does_not_expose_database_values(self):
        public_id = encode_id(42)

        self.assertNotIn('42', public_id)
        self.assertEqual(decode_id(public_id), 42)


class JwtAuthenticationTests(TestCase):
    def test_member_can_obtain_access_and_refresh_tokens(self):
        user = get_user_model().objects.create_user(
            username='synthetic-member',
            password='Synthetic-Password-123',
        )

        response = self.client.post(
            reverse('token_obtain_pair'),
            json.dumps({'username': user.username, 'password': 'Synthetic-Password-123'}),
            content_type='application/json',
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn('access', response.json())
        self.assertIn('refresh', response.json())
