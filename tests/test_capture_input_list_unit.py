"""Unit tests for capture_input as a list functionality in observe decorator.

These tests verify the _get_input_from_func_args method directly without requiring
a backend server connection.
"""

import pytest
from langfuse._client.observe import LangfuseDecorator


class TestCaptureInputListUnit:
    """Unit tests for capture_input list functionality."""

    def setup_method(self):
        """Set up test fixtures."""
        self.decorator = LangfuseDecorator()

    def test_capture_input_empty_list_returns_empty(self):
        """Test that an empty list results in empty input capture."""
        
        def sample_func(arg1, arg2, arg3):
            pass
        
        result = self.decorator._get_input_from_func_args(
            func=sample_func,
            is_method=False,
            capture_input=[],
            func_args=("value1", "value2", "value3"),
            func_kwargs={},
        )
        
        assert result == {"args": (), "kwargs": {}}

    def test_capture_input_list_positional_args(self):
        """Test that capture_input list captures specified positional arguments."""
        
        def sample_func(arg1, arg2, arg3):
            pass
        
        result = self.decorator._get_input_from_func_args(
            func=sample_func,
            is_method=False,
            capture_input=["arg1", "arg3"],
            func_args=("value1", "value2", "value3"),
            func_kwargs={},
        )
        
        # Should capture arg1 and arg3 (value1 and value3)
        assert result == {"args": ("value1", "value3"), "kwargs": {}}

    def test_capture_input_list_keyword_args(self):
        """Test that capture_input list captures specified keyword arguments."""
        
        def sample_func(arg1, arg2, arg3):
            pass
        
        result = self.decorator._get_input_from_func_args(
            func=sample_func,
            is_method=False,
            capture_input=["arg2", "arg3"],
            func_args=(),
            func_kwargs={"arg1": "value1", "arg2": "value2", "arg3": "value3"},
        )
        
        # Should only capture arg2 and arg3
        assert result == {"args": (), "kwargs": {"arg2": "value2", "arg3": "value3"}}

    def test_capture_input_list_mixed_positional_and_keyword(self):
        """Test capture_input list with mixed positional and keyword arguments."""
        
        def sample_func(arg1, arg2, arg3, arg4):
            pass
        
        result = self.decorator._get_input_from_func_args(
            func=sample_func,
            is_method=False,
            capture_input=["arg1", "arg3"],
            func_args=("value1", "value2"),  # arg1, arg2
            func_kwargs={"arg3": "value3", "arg4": "value4"},
        )
        
        # Should capture arg1 (positional) and arg3 (keyword)
        assert result == {"args": ("value1",), "kwargs": {"arg3": "value3"}}

    def test_capture_input_list_with_instance_method(self):
        """Test that capture_input list skips 'self' in instance methods."""
        
        def sample_method(self, param1, param2, param3):
            pass
        
        # Simulating a method call: instance.method(param1, param2, param3)
        # func_args includes self as first argument
        result = self.decorator._get_input_from_func_args(
            func=sample_method,
            is_method=True,
            capture_input=["param1", "param3"],
            func_args=("<self>", "value1", "value2", "value3"),
            func_kwargs={},
        )
        
        # Should capture param1 and param3, skipping self
        assert result == {"args": ("value1", "value3"), "kwargs": {}}

    def test_capture_input_list_with_class_method(self):
        """Test that capture_input list skips 'cls' in class methods."""
        
        def sample_classmethod(cls, param1, param2, param3):
            pass
        
        # Simulating a classmethod call
        result = self.decorator._get_input_from_func_args(
            func=sample_classmethod,
            is_method=True,
            capture_input=["param2"],
            func_args=("<cls>", "value1", "value2", "value3"),
            func_kwargs={},
        )
        
        # Should only capture param2
        assert result == {"args": ("value2",), "kwargs": {}}

    def test_capture_input_list_nonexistent_param(self):
        """Test that non-existent parameters in capture_input are ignored."""
        
        def sample_func(arg1, arg2):
            pass
        
        result = self.decorator._get_input_from_func_args(
            func=sample_func,
            is_method=False,
            capture_input=["arg1", "nonexistent", "arg2"],
            func_args=("value1", "value2"),
            func_kwargs={},
        )
        
        # Should capture arg1 and arg2, ignore nonexistent
        assert result == {"args": ("value1", "value2"), "kwargs": {}}

    def test_capture_input_list_partial_positional(self):
        """Test capture_input list when some args are positional and some are not."""
        
        def sample_func(arg1, arg2, arg3, arg4):
            pass
        
        result = self.decorator._get_input_from_func_args(
            func=sample_func,
            is_method=False,
            capture_input=["arg2", "arg4"],
            func_args=("value1", "value2", "value3"),  # arg1, arg2, arg3
            func_kwargs={"arg4": "value4"},
        )
        
        # Should capture arg2 (positional) and arg4 (keyword)
        assert result == {"args": ("value2",), "kwargs": {"arg4": "value4"}}

    def test_capture_input_list_excludes_sensitive_data(self):
        """Test that unlisted sensitive parameters are not captured."""
        
        def process_payment(amount, user_id, credit_card, cvv):
            pass
        
        result = self.decorator._get_input_from_func_args(
            func=process_payment,
            is_method=False,
            capture_input=["amount", "user_id"],  # Only capture non-sensitive fields
            func_args=("100.00", "user789", "4111111111111111", "456"),
            func_kwargs={},
        )
        
        # Should only capture amount and user_id, not credit_card or cvv
        assert result == {"args": ("100.00", "user789"), "kwargs": {}}
        # Verify sensitive data is NOT in the result
        assert "4111111111111111" not in str(result)
        assert "456" not in str(result)  # CVV should not be captured

    def test_capture_input_bool_true_captures_all(self):
        """Test that when capture_input is True (bool), all args are captured."""
        
        def sample_func(arg1, arg2, arg3):
            pass
        
        result = self.decorator._get_input_from_func_args(
            func=sample_func,
            is_method=False,
            capture_input=True,  # Note: bool, not list
            func_args=("value1", "value2", "value3"),
            func_kwargs={"extra": "value"},
        )
        
        # Should capture all args and kwargs
        assert result == {
            "args": ("value1", "value2", "value3"),
            "kwargs": {"extra": "value"},
        }

    def test_capture_input_list_with_defaults(self):
        """Test capture_input list with functions that have default parameters."""
        
        def sample_func(required1, required2, optional1="default1", optional2="default2"):
            pass
        
        # Only pass required args, test capturing optional params
        result = self.decorator._get_input_from_func_args(
            func=sample_func,
            is_method=False,
            capture_input=["required1", "optional1"],
            func_args=("req_value1", "req_value2"),
            func_kwargs={"optional1": "opt_value1"},
        )
        
        assert result == {"args": ("req_value1",), "kwargs": {"optional1": "opt_value1"}}

