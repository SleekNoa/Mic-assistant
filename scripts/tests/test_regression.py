#!/usr/bin/env python3
"""
Baseline regression tests for Mic-assistant.
Tests command interpretation and routing without executing actual actions.
"""
import unittest
import sys
import os
from unittest.mock import patch, MagicMock

# Add scripts directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'scripts'))

class TestUniversalAgentNavigation(unittest.TestCase):
    """Test universal_agent.py handle_navigate function."""
    
    def test_go_to_youtube(self):
        """Test 'go to youtube' returns correct navigation result."""
        from universal_agent import handle_navigate
        result = handle_navigate("go to youtube")
        self.assertEqual(result, "Navigation requested: youtube.")
    
    def test_open_google(self):
        """Test 'open google' returns correct navigation result."""
        from universal_agent import handle_navigate
        result = handle_navigate("open google")
        self.assertEqual(result, "Navigation requested: google.")
    
    def test_navigate_to_google_maps(self):
        """Test 'navigate to google maps' returns correct navigation result."""
        from universal_agent import handle_navigate
        result = handle_navigate("navigate to google maps")
        self.assertEqual(result, "Navigation requested: google maps.")
    
    def test_go_to_wikipedia(self):
        """Test 'go to wikipedia' returns correct navigation result."""
        from universal_agent import handle_navigate
        result = handle_navigate("go to wikipedia")
        self.assertEqual(result, "Navigation requested: wikipedia.")
    
    def test_open_amazon(self):
        """Test 'open amazon' returns correct navigation result."""
        from universal_agent import handle_navigate
        result = handle_navigate("open amazon")
        self.assertEqual(result, "Navigation requested: amazon.")
    
    def test_open_ms_paint(self):
        """Test 'open ms paint' returns correct app result."""
        from universal_agent import handle_navigate
        result = handle_navigate("open ms paint")
        self.assertEqual(result, "Launch requested: ms paint.")
    
    def test_go_to_paint(self):
        """Test 'go to paint' returns correct app result."""
        from universal_agent import handle_navigate
        result = handle_navigate("go to paint")
        self.assertEqual(result, "Launch requested: paint.")
    
    def test_open_notepad(self):
        """Test 'open notepad' returns correct app result."""
        from universal_agent import handle_navigate
        result = handle_navigate("open notepad")
        self.assertEqual(result, "Launch requested: notepad.")
    
    def test_open_calculator(self):
        """Test 'open calculator' returns correct app result."""
        from universal_agent import handle_navigate
        result = handle_navigate("open calculator")
        self.assertEqual(result, "Launch requested: calculator.")
    
    def test_unknown_application(self):
        """Test unknown application returns clarification message."""
        from universal_agent import handle_navigate
        result = handle_navigate("open unknownapplication")
        self.assertIn("don't recognize", result)
    
    def test_non_navigation_command(self):
        """Test non-navigation command returns helpful message."""
        from universal_agent import handle_navigate
        result = handle_navigate("hello world")
        self.assertIn("specify", result)
    
    def test_exact_matching_not_substring(self):
        """Test that 'google maps' matches exactly, not just 'google'."""
        from universal_agent import handle_navigate
        result = handle_navigate("go to google maps")
        self.assertEqual(result, "Navigation requested: google maps.")


class TestVoiceChatBubbleSpecialized(unittest.TestCase):
    """Test voice_chat_bubble.py specialized handlers."""
    
    def test_rick_roll_youtube_routing(self):
        """Test 'rick roll on youtube' triggers YouTube search."""
        from voice_chat_bubble import execute_mouse_keyboard_command
        result = execute_mouse_keyboard_command("rick roll on youtube")
        self.assertIn("YouTube search requested", result)
    
    def test_amazon_mouse_routing(self):
        """Test 'amazon wireless mouse' triggers Amazon search."""
        from voice_chat_bubble import execute_mouse_keyboard_command
        result = execute_mouse_keyboard_command("search for wireless mouse on amazon")
        self.assertIn("Amazon wireless mouse search", result)
    
    def test_wikipedia_ada_lovelace_routing(self):
        """Test 'wikipedia ada lovelace' triggers Wikipedia search."""
        from voice_chat_bubble import execute_mouse_keyboard_command
        result = execute_mouse_keyboard_command("search ada lovelace on wikipedia")
        self.assertIn("Wikipedia Ada Lovelace search", result)
    
    def test_where_is_my_mouse(self):
        """Test 'where is my mouse' reports position."""
        from voice_chat_bubble import execute_mouse_keyboard_command
        result = execute_mouse_keyboard_command("where is my mouse")
        self.assertIn("Mouse at X:", result)
    
    def test_where_can_i_find_python_no_false_trigger(self):
        """Test 'where can I find python' does NOT trigger mouse position."""
        from voice_chat_bubble import execute_mouse_keyboard_command
        result = execute_mouse_keyboard_command("where can I find python")
        self.assertNotIn("Mouse at X:", result)
    
    def test_volume_up(self):
        """Test 'volume up' triggers volume control."""
        from voice_chat_bubble import execute_mouse_keyboard_command
        result = execute_mouse_keyboard_command("volume up")
        self.assertIn("Volume increased", result)
    
    def test_volume_down(self):
        """Test 'volume down' triggers volume control."""
        from voice_chat_bubble import execute_mouse_keyboard_command
        result = execute_mouse_keyboard_command("volume down")
        self.assertIn("Volume decreased", result)


class TestIntelligentAgentContext(unittest.TestCase):
    """Test intelligent_agent.py context handling."""
    
    def test_navigation_updates_context(self):
        """Test navigation updates context correctly."""
        from intelligent_agent import IntelligentAgent
        agent = IntelligentAgent()
        result = agent.interpret("go to youtube")
        self.assertEqual(agent.context["last_action"], "navigate")
        self.assertEqual(agent.context["current_app"], "youtube")
    
    def test_app_open_updates_context(self):
        """Test app opening updates context correctly."""
        from intelligent_agent import IntelligentAgent
        agent = IntelligentAgent()
        result = agent.interpret("open ms paint")
        self.assertEqual(agent.context["last_action"], "launch")
        self.assertEqual(agent.context["current_app"], "ms paint")
    
    def test_scroll_updates_context(self):
        """Test scroll updates context correctly."""
        from intelligent_agent import IntelligentAgent
        agent = IntelligentAgent()
        result = agent.interpret("scroll down")
        self.assertEqual(agent.context["last_action"], "scroll_down")
    
    def test_click_updates_context(self):
        """Test click updates context correctly."""
        from intelligent_agent import IntelligentAgent
        agent = IntelligentAgent()
        result = agent.interpret("click")
        self.assertEqual(agent.context["last_action"], "click")
    
    def test_type_updates_context(self):
        """Test type updates context correctly."""
        from intelligent_agent import IntelligentAgent
        agent = IntelligentAgent()
        result = agent.interpret("type hello")
        self.assertEqual(agent.context["last_action"], "typing")
    
    def test_volume_updates_context(self):
        """Test volume updates context correctly."""
        from intelligent_agent import IntelligentAgent
        agent = IntelligentAgent()
        result = agent.interpret("volume up")
        self.assertEqual(agent.context["last_action"], "volume_up")


class TestNavigationUtils(unittest.TestCase):
    """Test the new shared navigation_utils module."""
    
    def test_handle_navigate_youtube(self):
        """Test handle_navigate for YouTube."""
        from navigation_utils import handle_navigate
        result = handle_navigate("go to youtube")
        self.assertEqual(result, "Navigation requested: youtube.")
    
    def test_handle_navigate_google_maps(self):
        """Test handle_navigate for Google Maps."""
        from navigation_utils import handle_navigate
        result = handle_navigate("open google maps")
        self.assertEqual(result, "Navigation requested: google maps.")
    
    def test_handle_navigate_ms_paint(self):
        """Test handle_navigate for MS Paint."""
        from navigation_utils import handle_navigate
        result = handle_navigate("open ms paint")
        self.assertEqual(result, "Launch requested: ms paint.")
    
    def test_handle_navigate_unknown(self):
        """Test handle_navigate for unknown target."""
        from navigation_utils import handle_navigate
        result = handle_navigate("open unknownapp")
        self.assertIn("don't recognize", result)
    
    def test_websites_dict_has_correct_urls(self):
        """Test that websites dictionary has correct URLs."""
        from navigation_utils import WEBSITES
        self.assertEqual(WEBSITES["youtube"], "https://www.youtube.com")
        self.assertEqual(WEBSITES["wikipedia"], "https://www.wikipedia.org")
        self.assertEqual(WEBSITES["google maps"], "https://maps.google.com")
    
    def test_non_navigation_command_returns_none(self):
        """Test that non-navigation commands return None."""
        from navigation_utils import handle_navigate
        result = handle_navigate("hello world")
        self.assertIsNone(result)
        result = handle_navigate("scroll down")
        self.assertIsNone(result)


class TestSkydiveAgentPlans(unittest.TestCase):
    """Test skydive_agent.py plan creation."""
    
    def test_youtube_rick_roll_plan(self):
        """Test YouTube Rick Roll creates correct plan."""
        from skydive_agent import SkydiveAgent
        agent = SkydiveAgent()
        plan = agent.interpret("YouTube Rick Roll")
        self.assertGreater(len(plan), 0)
        self.assertEqual(plan[0]["action"], "activate_edge")
        self.assertEqual(plan[1]["action"], "navigate")
        self.assertIn("youtube.com", plan[1]["params"]["url"])
    
    def test_google_maps_plan(self):
        """Test Google Maps Cedar Rapids creates correct plan."""
        from skydive_agent import SkydiveAgent
        agent = SkydiveAgent()
        plan = agent.interpret("Google Maps Cedar Rapids Airport")
        self.assertGreater(len(plan), 0)
        self.assertEqual(plan[0]["action"], "activate_edge")
        self.assertEqual(plan[1]["action"], "navigate")
        self.assertIn("google.com/maps", plan[1]["params"]["url"])
    
    def test_wikipedia_plan(self):
        """Test Wikipedia Ada Lovelace creates correct plan."""
        from skydive_agent import SkydiveAgent
        agent = SkydiveAgent()
        plan = agent.interpret("Wikipedia Ada Lovelace")
        self.assertGreater(len(plan), 0)
        self.assertEqual(plan[0]["action"], "activate_edge")
        self.assertEqual(plan[1]["action"], "navigate")
        self.assertIn("wikipedia.org", plan[1]["params"]["url"])

    def test_youtube_channel_plan(self):
        """Test iShowSpeed YouTube channel creates correct plan."""
        from skydive_agent import SkydiveAgent
        agent = SkydiveAgent()
        plan = agent.interpret("go to ishowspeed youtube")
        self.assertGreater(len(plan), 0)
        self.assertEqual(plan[0]["action"], "activate_edge")
        self.assertEqual(plan[1]["action"], "navigate")
        self.assertIn("youtube.com/@ishowspeed", plan[1]["params"]["url"])

    def test_youtube_search_for_mrbeast_plan(self):
        """Test 'search youtube for mrbeast' creates correct plan."""
        from skydive_agent import SkydiveAgent
        agent = SkydiveAgent()
        plan = agent.interpret("search youtube for mrbeast")
        self.assertGreater(len(plan), 0)
        self.assertEqual(plan[0]["action"], "activate_edge")
        self.assertEqual(plan[1]["action"], "navigate")
        self.assertIn("youtube.com/results", plan[1]["params"]["url"])
        self.assertIn("mrbeast", plan[1]["params"]["url"])


class TestVoiceControlCommands(unittest.TestCase):
    """Test voice_control.py command matching."""
    
    def test_youtube_rick_roll_matches(self):
        """Test YouTube Rick Roll triggers command."""
        from voice_control import execute_command
        result = execute_command("Open YouTube Rick Roll")
        self.assertTrue(result)
    
    def test_google_maps_matches(self):
        """Test Google Maps triggers command."""
        from voice_control import execute_command
        result = execute_command("Open Google Maps Cedar Rapids Airport")
        self.assertTrue(result)
    
    def test_wikipedia_matches(self):
        """Test Wikipedia triggers command."""
        from voice_control import execute_command
        result = execute_command("Open Wikipedia Ada Lovelace")
        self.assertTrue(result)
    
    def test_amazon_mouse_matches(self):
        """Test Amazon mouse search triggers command."""
        from voice_control import execute_command
        result = execute_command("Amazon wireless mouse")
        self.assertTrue(result)
    
    def test_volume_up_matches(self):
        """Test volume up triggers command."""
        from voice_control import execute_command
        result = execute_command("Volume up")
        self.assertTrue(result)
    
    def test_volume_down_matches(self):
        """Test volume down triggers command."""
        from voice_control import execute_command
        result = execute_command("Volume down")
        self.assertTrue(result)
    
    def test_mouse_position_matches(self):
        """Test mouse position triggers command."""
        from voice_control import execute_command
        result = execute_command("Where is mouse")
        self.assertTrue(result)


class TestAutomationModules(unittest.TestCase):
    """Test the new automation modules."""

    def test_keyboard_controller_initialization(self):
        """Test KeyboardController can be initialized."""
        from automation.keyboard_controller import KeyboardController
        kb = KeyboardController()
        self.assertIsNotNone(kb)

    def test_keyboard_controller_type_text(self):
        """Test KeyboardController.type_text returns correct dict."""
        from automation.keyboard_controller import KeyboardController
        kb = KeyboardController()
        result = kb.type_text("hello")
        self.assertEqual(result["status"], "requested")
        self.assertEqual(result["action"], "typing")
        self.assertEqual(result["text"], "hello")

    def test_keyboard_controller_press_key(self):
        """Test KeyboardController.press_key returns correct dict."""
        from automation.keyboard_controller import KeyboardController
        kb = KeyboardController()
        result = kb.press_key("enter")
        self.assertEqual(result["status"], "requested")
        self.assertEqual(result["key"], "enter")

    def test_mouse_controller_initialization(self):
        """Test MouseController can be initialized."""
        from automation.mouse_controller import MouseController
        mouse = MouseController()
        self.assertIsNotNone(mouse)

    def test_mouse_controller_get_position(self):
        """Test MouseController.get_position returns valid coords."""
        from automation.mouse_controller import MouseController
        mouse = MouseController()
        x, y = mouse.get_position()
        self.assertIsInstance(x, int)
        self.assertIsInstance(y, int)
        self.assertGreaterEqual(x, 0)
        self.assertGreaterEqual(y, 0)

    def test_mouse_controller_get_screen_size(self):
        """Test MouseController returns valid screen size."""
        from automation.mouse_controller import MouseController
        mouse = MouseController()
        w, h = mouse._get_screen_size()
        self.assertGreater(w, 0)
        self.assertGreater(h, 0)

    def test_screen_observer_initialization(self):
        """Test ScreenObserver can be initialized."""
        from automation.screen_observer import ScreenObserver
        observer = ScreenObserver()
        self.assertIsNotNone(observer)

    def test_screen_observer_get_screen_size(self):
        """Test ScreenObserver returns valid screen size."""
        from automation.screen_observer import ScreenObserver
        observer = ScreenObserver()
        w, h = observer.get_screen_size()
        self.assertGreater(w, 0)
        self.assertGreater(h, 0)

    def test_screen_observer_get_active_window(self):
        """Test ScreenObserver returns active window info."""
        from automation.screen_observer import ScreenObserver
        observer = ScreenObserver()
        window = observer.get_active_window()
        self.assertEqual(window["status"], "success")
        self.assertIn("title", window)

    def test_youtube_intent_go_to_youtube(self):
        """Test 'go to youtube' returns None (handled by handle_navigate)."""
        from navigation_utils import parse_youtube_intent
        result = parse_youtube_intent("go to youtube")
        self.assertIsNone(result)

    def test_youtube_intent_youtube_rick_roll(self):
        """Test 'youtube rick roll' triggers search."""
        from navigation_utils import parse_youtube_intent
        result = parse_youtube_intent("youtube rick roll")
        self.assertIsNotNone(result)
        self.assertEqual(result["intent"], "youtube_search")
        self.assertEqual(result["target"], "rick roll")

    def test_youtube_intent_ishowspeed_youtube(self):
        """Test 'go to ishowspeed youtube' triggers channel."""
        from navigation_utils import parse_youtube_intent
        result = parse_youtube_intent("go to ishowspeed youtube")
        self.assertIsNotNone(result)
        self.assertEqual(result["intent"], "youtube_channel")
        self.assertEqual(result["target"], "ishowspeed")

    def test_youtube_intent_search_youtube_for_mrbeast(self):
        """Test 'search youtube for mrbeast' triggers search."""
        from navigation_utils import parse_youtube_intent
        result = parse_youtube_intent("search youtube for mrbeast")
        self.assertIsNotNone(result)
        self.assertEqual(result["intent"], "youtube_search")
        self.assertEqual(result["target"], "mrbeast")

    def test_youtube_intent_rick_roll_on_youtube(self):
        """Test 'rick roll on youtube' triggers search."""
        from navigation_utils import parse_youtube_intent
        result = parse_youtube_intent("rick roll on youtube")
        self.assertIsNotNone(result)
        self.assertEqual(result["intent"], "youtube_search")
        self.assertEqual(result["target"], "rick roll")


class TestVoiceCommandRouter(unittest.TestCase):
    """Test voice command router for command vs dictation detection."""

    def test_is_command_navigation(self):
        """Test navigation commands are detected."""
        from voice_command_router import is_command
        self.assertTrue(is_command("go to youtube"))
        self.assertTrue(is_command("open google"))
        self.assertTrue(is_command("navigate to wikipedia"))

    def test_is_command_action(self):
        """Test action commands are detected."""
        from voice_command_router import is_command
        self.assertTrue(is_command("type hello"))
        self.assertTrue(is_command("click"))
        self.assertTrue(is_command("scroll down"))
        self.assertTrue(is_command("volume up"))

    def test_is_not_command_dictation(self):
        """Test dictation is not detected as command."""
        from voice_command_router import is_command
        self.assertFalse(is_command("Hello world"))
        self.assertFalse(is_command("The meeting is at 3pm"))
        self.assertFalse(is_command("This is a test"))

    def test_execute_voice_input_command_mode(self):
        """Test execute_voice_input in command mode."""
        from voice_command_router import execute_voice_input
        result = execute_voice_input("go to youtube", command_mode=True)
        self.assertEqual(result["mode"], "command")
        self.assertIn("Navigation requested", result["result"])

    def test_execute_voice_input_dictation_mode(self):
        """Test execute_voice_input in dictation mode."""
        from voice_command_router import execute_voice_input
        result = execute_voice_input("Hello world", command_mode=False)
        self.assertEqual(result["mode"], "dictation")

    def test_execute_voice_input_dictation_auto_detected(self):
        """Test dictation text auto-detected as non-command."""
        from voice_command_router import execute_voice_input
        result = execute_voice_input("The meeting is at 3pm", command_mode=True)
        self.assertEqual(result["mode"], "dictation")


class TestSafetyModule(unittest.TestCase):
    """Test safety module for permissions and audit logging."""

    def test_get_permission_level_safe(self):
        """Test safe actions have correct permission level."""
        from safety_module import get_permission_level
        self.assertEqual(get_permission_level("navigate"), "safe")
        self.assertEqual(get_permission_level("volume_up"), "safe")
        self.assertEqual(get_permission_level("scroll"), "safe")

    def test_get_permission_level_confirm(self):
        """Test confirm actions have correct permission level."""
        from safety_module import get_permission_level
        self.assertEqual(get_permission_level("click"), "confirm")
        self.assertEqual(get_permission_level("type"), "confirm")

    def test_get_permission_level_high_risk(self):
        """Test high-risk actions have correct permission level."""
        from safety_module import get_permission_level
        self.assertEqual(get_permission_level("map_zoom"), "high_risk")
        self.assertEqual(get_permission_level("purchase"), "high_risk")

    def test_authorize_safe_action(self):
        """Test safe actions are authorized."""
        from safety_module import authorize_action
        result = authorize_action("navigate")
        self.assertEqual(result["status"], "authorized")

    def test_authorize_confirm_action(self):
        """Test confirm actions require confirmation."""
        from safety_module import authorize_action
        result = authorize_action("click")
        self.assertEqual(result["status"], "confirm_required")

    def test_authorize_high_risk_action(self):
        """Test high-risk actions require confirmation."""
        from safety_module import authorize_action
        result = authorize_action("purchase")
        self.assertEqual(result["status"], "confirm_required")

    def test_emergency_stop(self):
        """Test emergency stop functionality."""
        from safety_module import (
            trigger_emergency_stop,
            check_emergency_stop,
            reset_emergency_stop,
        )
        reset_emergency_stop()
        self.assertFalse(check_emergency_stop())
        trigger_emergency_stop()
        self.assertTrue(check_emergency_stop())
        reset_emergency_stop()
        self.assertFalse(check_emergency_stop())

    def test_log_action(self):
        """Test action logging."""
        from safety_module import log_action, get_audit_log, clear_audit_log
        clear_audit_log()
        entry = log_action("test_action", {"detail": "value"})
        self.assertEqual(entry["action"], "test_action")
        self.assertIn("timestamp", entry)
        log = get_audit_log(10)
        self.assertGreater(len(log), 0)


if __name__ == "__main__":
    unittest.main(verbosity=2)