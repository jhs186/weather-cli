import pytest
import json
import os
import importlib
from pathlib import Path
from unittest.mock import patch, mock_open
import weather_cli.config as config_module


class TestLoadTranslation:
    """Tests for load_translation() function in config.py."""
    
    def test_load_translation_success(self, temp_locales_dir, monkeypatch):
        """Test successful loading of existing language file."""
        # Change to temp directory
        original_cwd = os.getcwd()
        try:
            os.chdir(temp_locales_dir.parent)
            monkeypatch.setenv("TOOL_LANGUAGE", "en")
            
            # Reload module to pick up new environment
            importlib.reload(config_module)
            
            result = config_module.load_translation()
            
            assert result is not None
            assert "menu-setup" in result
            assert "weather-info" in result
            assert result["menu-setup"]["message"] == "Select an option"
        finally:
            os.chdir(original_cwd)
            importlib.reload(config_module)
    
    def test_load_translation_fallback_to_english(self, temp_locales_dir, monkeypatch):
        """Test fallback to English when language file doesn't exist."""
        original_cwd = os.getcwd()
        try:
            os.chdir(temp_locales_dir.parent)
            monkeypatch.setenv("TOOL_LANGUAGE", "nonexistent")
            
            importlib.reload(config_module)
            
            result = config_module.load_translation()
            
            assert result is not None
            assert "menu-setup" in result
            assert "weather-info" in result
            # Should fall back to English
            assert result["menu-setup"]["message"] == "Select an option"
        finally:
            os.chdir(original_cwd)
            importlib.reload(config_module)
    
    def test_load_translation_different_language(self, temp_locales_dir, monkeypatch):
        """Test loading different language file."""
        original_cwd = os.getcwd()
        try:
            os.chdir(temp_locales_dir.parent)
            monkeypatch.setenv("TOOL_LANGUAGE", "es")
            
            importlib.reload(config_module)
            
            result = config_module.load_translation()
            
            assert result is not None
            assert "menu-setup" in result
            # Spanish translation should have Spanish text
            assert result["menu-setup"]["message"] == "Seleccione una opción"
        finally:
            os.chdir(original_cwd)
            importlib.reload(config_module)
    
    def test_load_translation_default_language(self, temp_locales_dir, monkeypatch):
        """Test default language when TOOL_LANGUAGE is not set."""
        original_cwd = os.getcwd()
        try:
            os.chdir(temp_locales_dir.parent)
            # Remove TOOL_LANGUAGE if it exists
            monkeypatch.delenv("TOOL_LANGUAGE", raising=False)
            
            importlib.reload(config_module)
            
            result = config_module.load_translation()
            
            assert result is not None
            assert "menu-setup" in result
            # Should default to English
            assert result["menu-setup"]["message"] == "Select an option"
        finally:
            os.chdir(original_cwd)
            importlib.reload(config_module)
    
    def test_load_translation_invalid_json(self, tmp_path, monkeypatch, capsys):
        """Test handling of invalid JSON file."""
        original_cwd = os.getcwd()
        try:
            os.chdir(tmp_path)
            locales_dir = tmp_path / "locales"
            locales_dir.mkdir()
            
            # Create invalid JSON file
            invalid_file = locales_dir / "en.json"
            invalid_file.write_text("invalid json content {")
            
            monkeypatch.setenv("TOOL_LANGUAGE", "en")
            
            # The exception will be raised during module reload because
            # config.py calls load_translation() at module level (line 29)
            # We need to catch it during reload, not when calling the function
            with pytest.raises(json.JSONDecodeError):
                importlib.reload(config_module)
        finally:
            os.chdir(original_cwd)
            # Restore to a valid state for subsequent tests
            # Create a valid en.json in the original directory if it doesn't exist or is invalid
            if os.path.exists("locales/en.json"):
                try:
                    # Try to validate it's valid JSON
                    with open("locales/en.json", "r", encoding="utf-8") as f:
                        json.load(f)
                except (json.JSONDecodeError, ValueError, FileNotFoundError):
                    # If invalid, create a minimal valid one
                    os.makedirs("locales", exist_ok=True)
                    with open("locales/en.json", "w", encoding="utf-8") as f:
                        json.dump({
                            "menu-setup": {
                                "message": "Select an option",
                                "choices": ["API KEY", "Languages"],
                                "menu-key": {"message": "", "prompt": "", "confirmation": ""},
                                "menu-lang": {"message": "", "confirmation": ""}
                            },
                            "weather-info": {}
                        }, f)
            # Reload module to restore it (this should work now with valid JSON)
            try:
                importlib.reload(config_module)
            except Exception:
                # If reload still fails, that's okay - other tests will handle it
                pass

