import os
import sys
from pathlib import Path
import unittest
from unittest.mock import patch, MagicMock
import sqlite3

sys.path.append(str(Path(__file__).resolve().parent.parent))

from src.database import (
    register_user,
    authenticate_user,
    get_user_credits,
    add_credits,
    deduct_credit,
    add_history_entry,
    get_user_history,
    add_custom_format,
    get_user_custom_formats,
    delete_custom_format,
    init_db,
)


class TestSaaSDatabase(unittest.TestCase):
    def setUp(self):
        # We patch DB_PATH to use a temp local file for testing
        self.db_patcher = patch("src.database.DB_PATH", "test_repurposer.db")
        self.db_patcher.start()
        # Initialize test database
        init_db()
        
        # Clear tables to ensure complete test isolation
        conn = sqlite3.connect("test_repurposer.db")
        try:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM users")
            cursor.execute("DELETE FROM history")
            cursor.execute("DELETE FROM custom_formats")
            conn.commit()
        finally:
            conn.close()

    def tearDown(self):
        self.db_patcher.stop()
        # Delete test db file
        if os.path.exists("test_repurposer.db"):
            try:
                os.remove("test_repurposer.db")
            except PermissionError:
                pass

    def test_user_registration_and_authentication(self):
        # Test registering a new user
        success, msg = register_user("testuser", "test@example.com", "securepassword123")
        self.assertTrue(success)
        self.assertIn("successful", msg.lower())

        # Test duplicate registration username
        success, msg = register_user("testuser", "another@example.com", "password")
        self.assertFalse(success)
        self.assertIn("username", msg.lower())

        # Test duplicate registration email
        success, msg = register_user("anotheruser", "test@example.com", "password")
        self.assertFalse(success)
        self.assertIn("email", msg.lower())

        # Test authentication success
        user = authenticate_user("testuser", "securepassword123")
        self.assertIsNotNone(user)
        self.assertEqual(user["username"], "testuser")
        self.assertEqual(user["email"], "test@example.com")
        self.assertEqual(user["credits"], 10)  # Starting credits

        # Test authentication failure (wrong password)
        user = authenticate_user("testuser", "wrongpassword")
        self.assertIsNone(user)

        # Test authentication failure (non-existent user)
        user = authenticate_user("nonexistent", "password")
        self.assertIsNone(user)

    def test_credit_management(self):
        # Register user
        register_user("credituser", "credit@example.com", "pass")
        user = authenticate_user("credituser", "pass")
        user_id = user["id"]

        # Deduct credit
        self.assertTrue(deduct_credit(user_id, 1))
        self.assertEqual(get_user_credits(user_id), 9)

        # Deduct multiple credits
        self.assertTrue(deduct_credit(user_id, 5))
        self.assertEqual(get_user_credits(user_id), 4)

        # Deduct too many credits (should fail)
        self.assertFalse(deduct_credit(user_id, 10))
        self.assertEqual(get_user_credits(user_id), 4)

        # Add credits
        self.assertTrue(add_credits(user_id, 20))
        self.assertEqual(get_user_credits(user_id), 24)

    def test_history_logging(self):
        register_user("historyuser", "history@example.com", "pass")
        user = authenticate_user("historyuser", "pass")
        user_id = user["id"]

        # Add history entries
        add_history_entry(
            user_id=user_id,
            input_type="text",
            input_content="Hello world source",
            format_key="twitter_thread",
            output_content="1/ Tweet reply",
            cost=0.002,
        )

        add_history_entry(
            user_id=user_id,
            input_type="youtube",
            input_content="http://youtube.com/...",
            format_key="linkedin_post",
            output_content="LinkedIn summary text",
            cost=0.005,
        )

        history = get_user_history(user_id)
        self.assertEqual(len(history), 2)
        # Newest first
        self.assertEqual(history[0]["format_key"], "linkedin_post")
        self.assertEqual(history[0]["cost"], 0.005)
        self.assertEqual(history[1]["format_key"], "twitter_thread")

    def test_custom_formats(self):
        register_user("formatuser", "format@example.com", "pass")
        user = authenticate_user("formatuser", "pass")
        user_id = user["id"]

        # Add custom format
        self.assertTrue(
            add_custom_format(
                user_id=user_id,
                name="Instagram Caption",
                system_prompt="You are an influencer...",
                user_prompt="Content: {content}",
            )
        )

        formats = get_user_custom_formats(user_id)
        self.assertEqual(len(formats), 1)
        self.assertEqual(formats[0]["name"], "Instagram Caption")
        format_id = formats[0]["id"]

        # Delete format
        self.assertTrue(delete_custom_format(user_id, format_id))
        formats_after = get_user_custom_formats(user_id)
        self.assertEqual(len(formats_after), 0)
